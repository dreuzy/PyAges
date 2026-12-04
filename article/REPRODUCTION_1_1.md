# Reproduction portable de l'article — profil 1.1

Ce document décrit le contrat de travail du candidat `1.1.0rc2`. Il ne déclare
pas une release publiée : tant que le tag annoté `1.1.0rc2` n'existe pas,
l'identité est `pretag-candidate` et tous les artefacts restent non publiables.
Le tag annoté `1.1.0rc1` est déjà publié ; il identifie uniquement le commit
`af0c839c4441662b1e6ffb36be2d3b93a2faeeab` et ne doit pas être déplacé.

## Profils et identités

Les profils sont définis dans `article/reproduction_profiles.yaml` :

- `core-1.0.2` conserve l'ordre des neuf étapes historiques ;
- `publication-1.1` ajoute les analyses reviewer, la campagne USGS portable et
  la validation de la preuve DREAM externe ;
- `postprocess-1.1` permet de reconstruire les produits dérivés à partir de
  campagnes numériques déjà terminées.

Les identités sont indépendantes du profil :

| Identité | Version attendue | Tag | Publication |
| --- | --- | --- | --- |
| `pretag-candidate` | prérelease de 1.1.0 | absent autorisé | non |
| `release-candidate` | prérelease de 1.1.0 | tag annoté égal à la version | non |
| `final-release` | 1.1.0 | tag annoté `1.1.0` | oui, avec DOI réservé |

Un même dossier de campagne ne peut pas être repris sous un autre couple
profil/identité. Pour promouvoir un candidat, construire un nouveau paquet et
une nouvelle archive à partir du commit et du tag revus ; ne pas réécrire les
manifestes du candidat précédent.

## Exécution hors du dépôt

Le dossier de campagne et toutes les dépendances volumineuses doivent être
placés hors du dépôt. Les commandes n'embarquent aucun chemin propre à une
machine :

```powershell
$env:PYTHONNOUSERSITE = "1"
python -m scripts.article.reproduce_article preflight `
  --output <campaign-dir> `
  --profile publication-1.1 `
  --identity pretag-candidate `
  --tracerlpm-config <tracerlpm-config> `
  --dream-archive <dream-archive>

python -m scripts.article.reproduce_article run `
  --output <campaign-dir> `
  --profile publication-1.1 `
  --identity pretag-candidate `
  --tracerlpm-config <tracerlpm-config> `
  --dream-archive <dream-archive> `
  --workers 6

python -m scripts.article.reproduce_article validate `
  --output <campaign-dir> `
  --profile publication-1.1 `
  --identity pretag-candidate
```

`run` est reprenable avec l'action `resume`. Le manifeste de campagne enregistre
pour chaque étape la commande, le commit, le composant, la durée et les sorties
attendues.

Le profil complet exige Windows, Excel desktop 64 bits avec Solver, le SDK
.NET 8, le classeur quatre-traceurs qualifié et le XLL TracerLPM. Ces deux
fichiers restent externes à Git. Depuis la racine du dépôt, les placer sous
`external/tracerlpm/`, répertoire explicitement ignoré par Git. Copier
`validation/tracerlpm/config/runner-config.article.example.yaml` vers un fichier
local ignoré par Git, puis passer ce fichier à `--tracerlpm-config`. Ses chemins
relatifs fonctionnent sans adaptation si la commande est lancée depuis la
racine du dépôt ; le préflight valide
leurs SHA-256 avant de lancer une campagne. Le XLL ne doit pas être installé
manuellement comme complément Excel : le runner charge le fichier exact indiqué
par `xll_path` dans l'instance Excel automatisée avec `RegisterXLL`. Dans
l'archive scientifique extraite, le classeur et le XLL sont rangés sous
`external/tracerlpm/` et sa configuration d'exemple utilise des chemins
relatifs à la racine de l'archive.

## Contrats USGS

L'interface stable est :

```text
python -m scripts.article.usgs prepare  --campaign <usgs-dir>
python -m scripts.article.usgs run      --campaign <usgs-dir>
python -m scripts.article.usgs assemble --campaign <usgs-dir>
python -m scripts.article.usgs validate --campaign <usgs-dir>
```

Le profil consomme exactement quatre manifestes sémantiques :

1. `prepared_inputs_manifest.json` ;
2. `run_contract.json` ;
3. `assembled/assembly_contract.json` ;
4. `validation/validation_contract.json`.

Les dates, durées et informations de machine sont séparées dans les fichiers
`*_execution.json`. Les quatre contrats ci-dessus sont copiés dans le paquet
éditorial et les résultats complets, y compris les états MCMC retenus, restent
dans l'archive scientifique.

## Preuve DREAM externe

La comparaison DREAM n'est ni exécutée ni ajoutée à Git. Son archive reste
externe et est décrite dans `article/external_evidence.yaml` par son nom, sa
taille, son SHA-256 et, pour la release finale, son URL pérenne ou DOI.

```powershell
python -m scripts.release.validate_external_evidence `
  --registry article/external_evidence.yaml `
  --evidence-id dreamzs-mh-rc1-m2 `
  --archive <dream-archive> `
  --identity pretag-candidate `
  --output <dream-validation.json>
```

Le validateur ne décompresse pas et n'exécute jamais l'archive. Le registre est
actuellement `pending-final-archive` : une campagne complète doit donc attendre
que le nom, la taille et le SHA-256 définitifs soient renseignés.
Le préflight du profil complet applique ce contrôle immédiatement : il faut lui
passer aussi `--dream-archive`, et non attendre l'étape `dream_validate` après
les calculs numériques.

## Paquet, archive et bundle modulaire

Le registre `article/publication_artifacts.yaml` sélectionne les produits
reviewer et les quatre contrats USGS qui rejoignent le paquet éditorial. Le
constructeur d'archive conserve la campagne complète et le snapshot source.

Pour un transfert entre ordinateurs ou un dépôt Zenodo, le layout recommandé
est `modular` :

```powershell
python -m scripts.release.build_zenodo_bundle `
  --archive <reproduction-archive> `
  --output <bundle-dir> `
  --zip-output <bundle.zip> `
  --tracerlpm-workbook <TracerLPM-workbook> `
  --tracerlpm-xll <TracerLPM-addin> `
  --layout modular `
  --draft
```

Les modules sont séparés par responsabilité : source et protocole, résultats du
noyau article, analyses reviewer, entrées USGS préparées, résultats USGS, chaînes
USGS retenues et preuves externes. Chaque ZIP de module contient son propre
`MODULE_MANIFEST.json`; le bundle racine enregistre aussi la taille et le
SHA-256 de chaque module.

Après extraction du ZIP racine, exécuter d'abord `python verify_bundle.py` à la
racine du bundle. Pour inspecter ou rejouer les contenus, extraire ensuite tous
les ZIP de `modules/` dans un même dossier de reconstruction vide. Leurs chemins
internes portent déjà les préfixes `campaign/`, `source/` et `external/`.
