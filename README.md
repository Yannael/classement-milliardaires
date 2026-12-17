# CSV de milliardaires par pays et année — Gapminder

Générer un CSV des personnes ou familles rattachées à un pays pour une année
choisie, à partir du dataset Gapminder. Le script `extraire_csv_milliardaires.py`
classe les entrées par fortune décroissante et estime leur fortune en milliards
de dollars courants de l'année demandée, arrondie au dixième.

## Installation

Prérequis : Git et [uv](https://docs.astral.sh/uv/). Le projet utilise Python 3.14 ;
`uv` gère l'environnement et les dépendances.

Depuis le dossier contenant ce README :

```bash
uv sync
```

Cloner ensuite le [dépôt Gapminder d'origine](https://github.com/open-numbers/ddf--gapminder--billionaires)
à côté du script, en conservant son nom :

```bash
git clone https://github.com/open-numbers/ddf--gapminder--billionaires.git
```


## Générer un CSV

Les arguments `--pays` et `--annee` sont obligatoires. Le pays est son code DDF à
trois lettres : `fra` pour la France, `bel` pour la Belgique.

```bash
uv run python extraire_csv_milliardaires.py --pays fra --annee 2025
uv run python extraire_csv_milliardaires.py --pays bel --annee 2025
```

Les fichiers sont créés à côté du script :

```text
milliardaires_fra_2025.csv
milliardaires_bel_2025.csv
```

Le nom suit le format `milliardaires_<pays>_<annee>.csv`. 

La copie locale vérifiée fournit 86 entrées françaises et 13 entrées belges
pour 2025. 


## Colonnes exportées

| Colonne | Contenu |
|---|---|
| `person` | Identifiant Gapminder de la personne ou du groupe |
| `first_name` | Prénom déduit du nom complet et du nom de famille |
| `last_name` | Nom de famille fourni par Gapminder |
| `gender` | Genre renseigné dans la source |
| `birth_year` | Année de naissance |
| `country` | Code pays attribué par Gapminder |
| `industry` | Secteur d'activité |
| `company` | Entreprise |
| `source` | Origine de la fortune, et non fournisseur Forbes/Hurun |
| `title` | Fonction ou titre renseigné |
| `fortune_milliards_usd_<annee>` | Fortune estimée en milliards USD courants de l'année choisie |

`first_name` est déduit en retirant `last_name` à la fin de `name`, en tenant compte
des suffixes tels que « Jr. ». Les prénoms composés et les prénoms multiples d'une
entrée collective sont conservés. Si le nom de famille manque ou ne correspond
pas au nom complet, le prénom reste vide. 

Le CSV utilise un séparateur `;`, une virgule décimale et l'encodage UTF-8 avec BOM,
pour faciliter son ouverture dans Excel en configuration française.

## Données et calcul des fortunes

Gapminder combine les classements Forbes et Hurun. Voir la
[documentation du dataset](https://www.gapminder.org/data/documentation/billionaires-dataset/)
et le [code de construction](https://github.com/open-numbers/ddf--gapminder--billionaires/blob/master/etl/scripts/create_unified_dataset.py).

Le script lit trois fichiers du dépôt local :

- `ddf--entities--person.csv` : identités et pays ;
- `ddf--datapoints--worth--by--person--time.csv` : fortunes par personne et année ;
- `etl/source/gdp_inflation_conversion_rates.csv` : coefficients de conversion monétaire.

Il filtre `country` et `time`, puis joint les personnes aux fortunes sur `person`.
La variable DDF `worth` est exprimée en **millions de dollars constants de 2021**.
Pour estimer la fortune en milliards de dollars courants de l'année demandée :

```text
fortune = worth / 1000 / coefficient_de_l_annee
```

Le coefficient de 2025 vaut `0,8782862945867413`.

## Licence des données et attribution

Gapminder déclare le dataset final sous **Creative Commons Attribution 4.0
International (CC BY 4.0)** dans son
[`datapackage.json`](https://github.com/open-numbers/ddf--gapminder--billionaires/blob/master/datapackage.json).
Cette déclaration concerne le dataset ; elle ne constitue pas une attribution de
licence au code de ce projet.

La [licence CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr) autorise
le partage et l'adaptation, y compris commercialement, sous réserve notamment de
créditer la source, de fournir un lien vers la licence et d'indiquer les modifications.

Pour citer les CSV générés par ce dépôt, utiliser :

- Version longue : 

> Données issues du dataset Gapminder Billionaires, d'après Forbes et Hurun —
> [dépôt d'origine](https://github.com/open-numbers/ddf--gapminder--billionaires),
> [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
> Modifications : sélection par pays et année, inférence des prénoms et conversion
> estimative en milliards de dollars courants, arrondie au dixième.

- Version courte:

> Classement des milliardaires, [Gapminder Open Numbers](https://github.com/open-numbers/ddf--gapminder--billionaires), 2025, CC BY 4.0.
