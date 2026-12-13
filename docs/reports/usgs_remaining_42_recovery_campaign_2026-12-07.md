# Campagne de récupération des 42 cas USGS non qualifiés

> Mise à jour du 8 décembre 2026 : une campagne terminale supplémentaire,
> `recovery_hard`, a été explicitement autorisée pour les cas encore non
> qualifiés. Elle remplace l'absence de prolongation automatique décrite dans
> ce protocole initial ; voir
> `usgs_hard_remaining_campaign_2026-12-08.md`.

## État consolidé au 8 décembre 2026

Les trois premières exécutions sont terminées :

- `recovery_likely` a qualifié 16 cas sur 19 ;
- le pilote `recovery_pilot` a qualifié directement 4 cas sur 23 ;
- la production `recovery_accessible`, définie après lecture des diagnostics du
  pilote, a qualifié ses 7 cas sur 7 dès son premier palier.

La récupération apporte donc 27 qualifications supplémentaires parmi les 42
cas initialement non qualifiés. Le bilan consolidé passe de 663/705 à
**690/705 (97,9 %)** : 464/464 cas à un paramètre, 211/223 cas à deux
paramètres et 15/18 cas à trois paramètres. Les 15 cas encore non qualifiés
sont composés de 12 cas à deux paramètres et de 3 cas à trois paramètres.

Les sept cas accessibles ont tous conservé huit températures et `Tmax=1000` :

| Cas | Pas par température | R-hat max | ESS bulk min | ESS tail min |
|---|---:|---:|---:|---:|
| `PDBRPAS1-27__L640` | 12 000 | 1,027631 | 225,802 | 634,123 |
| `PDBRPAS1-51__L626` | 12 000 | 1,008199 | 762,034 | 534,305 |
| `HPAQPAS1-64__L1161` | 16 000 | 1,038374 | 163,686 | 273,666 |
| `CACBPAS1-29__L986` | 16 000 | 1,042601 | 109,431 | 527,594 |
| `OZRKPAS1-07__L151` | 16 000 | 1,033023 | 210,153 | 689,345 |
| `PDBRPAS1-43__L634` | 20 000 | 1,023345 | 186,776 | 699,753 |
| `BISCPAS1-18__L18` | 20 000 | 1,004947 | 1 603,928 | 1 440,911 |

Une production terminale `recovery_promoted` est engagée pour les sept autres
pilotes qui respectent à la fois les critères de communication et la règle de
progrès enregistrée. Les longueurs sont issues de la projection ESS plafonnée :

| Cas | Production terminale |
|---|---:|
| `PDBRPAS1-33__L632` | 27 000 |
| `PDBRPAS1-42__L635` | 30 000 |
| `PDBRPAS1-18__L631` | 30 000 |
| `CMORPAS1-51__L786` | 35 000 |
| `HPAQPAS1-71__L1163` | 35 000 |
| `SECPPASG-BW-22__L470` | 35 000 |
| `PDBRPAS1-05__L591` | 35 000 |

Cette production n'a pas de prolongation automatique supplémentaire. Les cinq
autres pilotes (`BISCPAS1-21__L21`, `CACBPAS1-06__L982`,
`HPAQPAS1-34__L1154`, `PDBRPAS1-04__L590`, `PDBRPAS1-53__L628`) ne satisfont
pas la règle de progrès et restent à retuner ou à cartographier. Les trois
échecs arrivés au plafond de `recovery_likely` (`FLORPAS1-02__L85`,
`HPAQPAS1-70__L1162`, `CMORPAS1-41__MULTI`) sont également conservés comme
non résolus par ce protocole.

## Décision

La campagne doit être exécutée en deux phases indépendantes. Les 42 cas ne
doivent pas être soumis à une même prolongation : 19 disposent déjà d'un
protocole de production défendable, tandis que 23 nécessitent d'abord un pilote
instrumenté. Cette séparation évite de transformer un problème de géométrie ou
de communication entre températures en une simple dépense de pas MCMC.

Les deux jeux de plans sont définis dans
`scripts/qualification/run_usgs_tempered_ess_extension.py` :

- `recovery_likely` : 19 productions ciblées, avec arrêt dès qualification ;
- `recovery_pilot` : 23 pilotes diagnostiques, sans échec du processus lorsque
  les seuils USGS finaux ne sont pas encore atteints.

Les seuils de qualification restent inchangés : R-hat maximal inférieur ou
égal à 1,10, ESS bulk minimal supérieur ou égal à 100 et ESS tail minimal
supérieur ou égal à 100. Six ensembles indépendants sont conservés dans les
deux phases. Les diagnostics sont calculés uniquement sur les chaînes froides,
après 20% de burn-in.

## Paramètres communs retenus

La covariance de proposition est reconstruite à partir des tirages compétitifs
de la campagne complète, définis par une valeur de l'objectif L1 située au plus
8 points au-dessus du meilleur tirage. Elle est rendue définie positive puis
appliquée avec un multiplicateur de 0,35. Les états finaux dispersés du pilote
initial sont conservés.

Ces choix reprennent le mécanisme qui a récupéré `BISCPAS1-07__L7` et
`CVALPAS1-17__L1072`. Ils modifient le mélange, mais ni la cible, ni les bornes,
ni les données, ni les seuils de qualification.

| Phase | Proposition | Températures | Tmax | Burn-in | Ensembles |
|---|---|---:|---:|---:|---:|
| Production probable | covariance `valley_aligned`, multiplicateur 0,35 | 6 | 300 | 20% | 6 |
| Pilote 3D/sévère | covariance `valley_aligned`, multiplicateur 0,35 | 8 | 1 000 | 20% | 6 |

Tmax=300 est retenu pour les difficultés modérées, conformément au protocole
validé sur CVAL. Pour les géométries 3D ou fortement séparées, Tmax=1 000 est
associé à huit températures afin de chauffer suffisamment la cible sans
espacer excessivement les échanges adjacents.

## Phase 1 — 19 productions ciblées

Chaque second palier est un nouveau calcul complet à la longueur indiquée, et
non la continuation du premier. Il n'est exécuté que si le premier palier ne
qualifie pas le cas.

| Cas | Palier 1 | Plafond | Motif |
|---|---:|---:|---|
| `HPAQPAS1-77__L1165` | 9 000 | 13 000 | seul l'ESS bulk échoue après 6 000 pas standard |
| `PDBRPAS1-17__L603` | 12 000 | 20 000 | R-hat presque au seuil, tail déjà proche |
| `PDBRPAS1-47__L622` | 19 000 | 26 000 | ESS tail limitant |
| `CLOWPAS1-31__L297` | 12 000 | 20 000 | mélange modéré, proposition à réaligner |
| `NACPPASGB-51__L410` | 12 000 | 20 000 | mélange modéré |
| `PDBRPAS1-21__L605` | 12 000 | 20 000 | mélange modéré |
| `SECPPASG-C-47__L475` | 12 000 | 20 000 | vallée très corrélée |
| `GLACPAS1-51__L669` | 12 000 | 20 000 | vallée très corrélée |
| `GLACPAS1-62__L673` | 15 000 | 20 000 | ESS tail limitant |
| `SECPPASG-C-38__L476` | 12 000 | 20 000 | vallée très corrélée |
| `FLORPAS1-02__L85` | 15 000 | 21 000 | ESS tail limitant |
| `HPAQPAS1-70__L1162` | 13 000 | 20 000 | R-hat et bulk limitants |
| `PDBRPAS1-10__L596` | 13 000 | 20 000 | R-hat et bulk limitants |
| `PDBRPAS1-11__L597` | 14 000 | 20 000 | R-hat et bulk limitants |
| `PDBRPAS1-48__L623` | 15 000 | 20 000 | bulk limitant, tail proche du seuil |
| `SECPPASG-C-39__L473` | 18 000 | 24 000 | bulk et tail limitants |
| `CMORPAS1-41__MULTI` | 16 000 | 22 000 | séparation de chaînes |
| `PDBRPAS1-08__L594` | 16 000 | 22 000 | séparation de chaînes |
| `PDBRPAS1-36__L633` | 8 000 | 12 000 | meilleur candidat 3D : R-hat=1,107 et tail=92,8 |

`HPAQPAS1-77__L1165` n'est pas prolongé une troisième fois avec la proposition
standard : son résultat à 6 000 pas indique que la longueur seule ne produit
pas une croissance régulière de l'ESS minimal. Il est donc réaligné comme les
cas de priorité B.

## Phase 2 — 23 pilotes instrumentés

Les pilotes utilisent 8 000 pas par température, huit températures et Tmax=1
000. Ils couvrent les six cas 3D restants et les dix-sept cas classés comme
séparation sévère.

Cas 3D :

- `PDBRPAS1-27__L640`, `PDBRPAS1-33__L632`, `PDBRPAS1-42__L635` ;
- `OZRKPAS1-07__L151`, `PDBRPAS1-18__L631`, `PDBRPAS1-43__L634`.

Cas à séparation sévère :

- `BISCPAS1-03__L4`, `BISCPAS1-21__L21` ;
- `HPAQPAS1-64__L1161`, `HPAQPAS1-71__L1163`, `HPAQPAS1-34__L1154` ;
- `CACBPAS1-29__L986`, `CACBPAS1-06__L982` ;
- `CMORPAS1-51__L786`, `GLACPAS1-75__L677` ;
- `PDBRPAS1-51__L626`, `PDBRPAS1-04__L590`, `PDBRPAS1-28__L609`,
  `PDBRPAS1-23__L606`, `PDBRPAS1-53__L628`, `PDBRPAS1-05__L591` ;
- `BISCPAS1-18__L18`, `SECPPASG-BW-22__L470`.

### Règle de promotion après pilote

Un cas est arrêté immédiatement s'il passe les seuils USGS. Sinon, il n'est
promu vers une production longue que si le sampler communique correctement et
si les diagnostics progressent.

Conditions de communication :

- acceptation de proposition froide comprise entre 0,15 et 0,45 ;
- acceptation minimale des échanges adjacents supérieure ou égale à 0,15 ;
- au moins 60 allers-retours chaud-froid cumulés sur les six ensembles ;
- aucune chaîne durablement confinée dans une branche sans échange observé.

Il faut en plus satisfaire l'une des deux conditions de progrès :

1. R-hat maximal inférieur ou égal à 1,30 et ESS bulk et tail minimaux au
   moins égaux à 20 ;
2. réduction d'au moins 40% de l'excès `R-hat - 1` et doublement des deux ESS
   minimaux par rapport à la campagne commune.

La longueur de production proposée est ensuite :

`N = arrondi_1000(1,5 × 8000 × max(100 / ESS_bulk, 100 / ESS_tail, 1))`.

Elle est plafonnée à 30 000 pas pour les cas 3D et à 35 000 pour les cas de
séparation sévère. Le cas est alors classé « non résolu par ce protocole » s'il
échoue encore ; il ne doit pas être prolongé automatiquement.

### Retouche conditionnelle des réglages

- acceptation froide inférieure à 0,15 : réduire le multiplicateur de 0,35 à
  0,20 ;
- acceptation froide supérieure à 0,50 : augmenter le multiplicateur à 0,50 ;
- échanges inférieurs à 0,15 malgré une bonne acceptation froide : conserver
  Tmax=1 000 et passer de huit à dix températures avant d'envisager une
  température maximale supérieure ;
- communication correcte sans amélioration de R-hat/ESS : cartographier la
  surface objective et traiter le résultat comme une possible
  non-identifiabilité, plutôt que multiplier les pas.

## Exécution contrôlée

Préparer d'abord chaque sortie sans lancer de calcul :

```powershell
$python = '..\pyages-runs\venv-tempering\Scripts\python.exe'
$campaign = '..\pyages-runs\usgs-tempered-full'
$source = '..\pyages-runs\usgs-prepared-source'

& .\scripts\qualification\launch_usgs_tempered_ess_extension.ps1 `
  -Python $python -Campaign $campaign -Source $source `
  -Output '..\pyages-runs\usgs-tempered-recovery-likely' `
  -Workers 8 -PlanSet recovery_likely -PrepareOnly

& .\scripts\qualification\launch_usgs_tempered_ess_extension.ps1 `
  -Python $python -Campaign $campaign -Source $source `
  -Output '..\pyages-runs\usgs-tempered-recovery-pilot' `
  -Workers 8 -PlanSet recovery_pilot -PrepareOnly
```

Après inspection des deux fichiers `protocol.json`, relancer les mêmes
commandes sans `-PrepareOnly`. La phase `recovery_likely` doit être terminée et
analysée avant toute production issue des pilotes.

Un fichier `STOP.request` placé dans une sortie arrête proprement la campagne à
la fin du palier en cours. Les sorties, graines et références restent séparées
des campagnes antérieures.

## Budget maximal

Le premier palier des 19 productions représente 9,18 millions de propositions
tempérées. Si aucun cas ne passe au premier palier, les seconds paliers portent
ce total à 22,86 millions. Les 23 pilotes représentent 8,832 millions de
propositions. Le budget initial complet est donc compris entre 18,012 et
31,692 millions de propositions, avant les productions conditionnelles issues
des pilotes.

Ce budget est volontairement borné. Le résultat attendu n'est pas que les 42
cas passent nécessairement, mais que chaque cas soit soit qualifié, soit placé
dans une catégorie justifiée : production prometteuse, sampler à retuner, ou
non-identifiabilité probable.
