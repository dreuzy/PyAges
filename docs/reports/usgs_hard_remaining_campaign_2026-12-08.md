# Campagne terminale des cas USGS encore non qualifiés

## Décision du 8 décembre 2026

Une dernière campagne bornée, `recovery_hard`, est lancée automatiquement après
la fin propre de `recovery_promoted`. Elle couvre les huit cas déjà non résolus
et ajoute uniquement les cas de `recovery_promoted` qui resteraient non
qualifiés. Les cas qualifiés par la campagne précédente sont exclus au moment
du lancement et enregistrés dans `selection.json`.

Ce lot ne corrige pas un défaut de communication du sampler : les acceptations
froides observées sont comprises entre 0,164 et 0,256, les acceptations minimales
des échanges entre températures entre 0,270 et 0,470, et les allers-retours sont
nombreux. Le risque résiduel porte sur une ESS minimale faible, une convergence
lente entre branches ou une non-identifiabilité. Le protocole conserve donc la
covariance `valley_aligned` et le multiplicateur 0,35, mais utilise huit
températures et `Tmax=1000` pour les huit cas.

## Plans certains

Les longueurs suivent la projection

`arrondi_5000(1,2 × N × max(100 / ESS_bulk, 100 / ESS_tail, 1))`,

avec un plafond à 60 000 pas par température. Chaque production comporte six
ensembles indépendants et 20 % de burn-in.

| Cas | Origine | Pas/température |
|---|---|---:|
| `BISCPAS1-21__L21` | pilote 8 000 | 55 000 |
| `CACBPAS1-06__L982` | pilote 8 000 | 60 000 |
| `HPAQPAS1-34__L1154` | pilote 8 000 | 55 000 |
| `PDBRPAS1-04__L590` | pilote 8 000 | 60 000 |
| `PDBRPAS1-53__L628` | pilote 8 000 | 60 000 |
| `FLORPAS1-02__L85` | production 21 000 | 45 000 |
| `HPAQPAS1-70__L1162` | production 20 000 | 60 000 |
| `CMORPAS1-41__MULTI` | production 22 000 | 60 000 |

Le budget certain est de 21,84 millions de propositions tempérées.

## Fallback conditionnel

Les sept cas de `recovery_promoted` disposent chacun d'un fallback terminal à
60 000 pas. Un fallback n'est retenu que si le cas reste non qualifié dans le
fichier `progress.json` complet de la campagne précédente. Le budget maximal,
si les sept échouent, est de 42 millions de propositions.

Il n'existe pas de prolongation automatique après `recovery_hard`. Un échec à
ce stade est classé `hard_recovery_complete_unqualified` et doit être interprété
à l'aide des surfaces objectives plutôt que par une nouvelle multiplication
automatique des pas MCMC.

## Chaînage

Le script `wait_then_launch_usgs_recovery_hard.ps1` exige simultanément :

- la présence de `COMPLETE.marker` dans `recovery_promoted` ;
- la phase `complete` dans son `progress.json` ;
- l'absence d'une campagne `recovery_hard` déjà terminée ou en cours.

Si le processus précédent disparaît sans marqueur de fin, le chaînage échoue
fermement et écrit `CHAIN_FAILED.json`. Le lancement effectif et la sélection
des cas sont consignés dans `CHAIN_LAUNCH.json`, `selection.json` et
`logs/chain.log`.
