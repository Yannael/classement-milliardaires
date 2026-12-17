"""Exporter les milliardaires d'un pays pour une année, en milliards USD courants."""

import argparse
from pathlib import Path
import re

import pandas as pd

DOSSIER = Path(__file__).resolve().parent
DEPOT = DOSSIER / "ddf--gapminder--billionaires"
COLONNES_PERSONNES = [
    "person", "first_name", "last_name", "gender", "birth_year",
    "country", "industry", "company", "source", "title",
]


def inferer_prenom(name, last_name):
    """Retirer le nom de famille final ; laisser vide si l'inférence est incertaine."""
    if pd.isna(name) or pd.isna(last_name) or not str(last_name).strip():
        return pd.NA
    correspondance = re.fullmatch(
        rf"(.+?)\s+{re.escape(str(last_name).strip())}(?:,?\s+(?:Jr\.?|Sr\.?|II|III|IV))?",
        str(name).strip(), flags=re.IGNORECASE,
    )
    return correspondance.group(1).strip() if correspondance else pd.NA


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annee", type=int, required=True, help="Année des fortunes, par exemple 2025.")
    parser.add_argument("--pays", type=str.lower, required=True, help="Code pays DDF : fra pour la France, bel pour la Belgique.")
    args = parser.parse_args()
    personnes = pd.read_csv(DEPOT / "ddf--entities--person.csv", dtype={"birth_year": "Int64"})
    fortunes = pd.read_csv(DEPOT / "ddf--datapoints--worth--by--person--time.csv")
    if args.pays not in personnes["country"].dropna().values:
        parser.error(f"Code pays inconnu dans les données : {args.pays}.")
    if args.annee not in fortunes["time"].values:
        parser.error(
            f"Aucune observation DDF pour {args.annee} ; "
            f"dernière année disponible : {int(fortunes['time'].max())}."
        )
    coefficients = pd.read_csv(DEPOT / "etl/source/gdp_inflation_conversion_rates.csv")
    coefficient = coefficients.loc[coefficients["time"].eq(args.annee), "conversion_rate"]
    if len(coefficient) != 1 or pd.isna(coefficient.iloc[0]) or coefficient.iloc[0] <= 0:
        parser.error(f"Coefficient de conversion absent ou invalide pour {args.annee}.")

    personnes["first_name"] = [
        inferer_prenom(name, last_name)
        for name, last_name in zip(personnes["name"], personnes["last_name"])
    ]
    resultat = personnes.loc[personnes["country"].eq(args.pays), COLONNES_PERSONNES].merge(
        fortunes.loc[fortunes["time"].eq(args.annee), ["person", "worth"]],
        on="person", validate="one_to_one",
    ).dropna(subset=["worth"]).sort_values("worth", ascending=False)

    if resultat.empty:
        parser.error(f"Aucune fortune renseignée pour {args.pays} en {args.annee}.")
    colonne_fortune = f"fortune_milliards_usd_{args.annee}"
    resultat[colonne_fortune] = (
        resultat["worth"] / 1000 / coefficient.iloc[0]
    ).round(1)
    resultat = resultat[COLONNES_PERSONNES + [colonne_fortune]].rename(
        columns={"source": "wealth_source"}
    )
    sortie = DOSSIER / f"milliardaires_{args.pays}_{args.annee}.csv"
    resultat.to_csv(sortie, index=False, encoding="utf-8-sig")
    print(f"{len(resultat)} entrées exportées : {sortie}")
