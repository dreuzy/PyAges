# Audit de simplification : reliquats des versions passées — 8 septembre 2026

> Réaudit du 29 novembre 2026 : les derniers adaptateurs internes de cible MH
> et de résolution de classe LPM sont supprimés. Le workflow temporel consomme
> directement les champs garantis par `TemporalConfig`. L'inventaire complet
> des classes confirme que les héritages restants ont tous un rôle actuel.

## Conclusion

Ici, « héritage » désigne le **code ancien encore conservé pour continuer à
accepter d'anciens noms, formats ou chemins d'exécution**. Il ne désigne pas
l'héritage entre classes Python.

Cette itération retire ces couches de compatibilité actives. Le code exécutable
n'accepte désormais qu'un vocabulaire de configuration, et une exécution
Metropolis-Hastings (MH) d'une seule chaîne est exactement le cas `chains: 1`
du moteur commun.

Ces ruptures retirent des noms, des commandes et des classes que du code
externe pouvait encore appeler. La branche les publie sous l'identité 1.0.2
retenue pour cette livraison.

## Ce qui a été supprimé

### Compatibilité de configuration

- suppression de `pyages/config/migration.py` et de la commande
  `pyages config migrate` ;
- suppression des conversions implicites d'anciens noms et des heuristiques de
  chemins dépendant de la racine du dépôt ;
- un seul contrat exécutable : `schema_version: 3`, avec tous les chemins
  relatifs résolus depuis le répertoire du YAML ;
- conversion des exemples, profils Ploemeur et profils archivés encore testés
  vers ce contrat.

Un ancien fichier échoue donc clairement au chargement. Cette erreur est plus
sûre qu'une traduction silencieuse dont le résultat scientifique pourrait être
mal compris.

### Une ou plusieurs chaînes MH

Les classes `MHCalibrationCfg`, `SingleDateMetropolisCfg` et
`TemporalMetropolisCfg` ont été remplacées par une seule classe
`MetropolisHastingsCfg`. Les workflows single-date, temporel et Ploemeur
composent tous cette même configuration.

Le nombre de chaînes est un entier :

```yaml
calibration:
  metropolis_hastings:
    chains: 1  # une chaîne
```

Passer à 4 ne change ni de modèle de configuration ni de moteur. Cela ajoute
des chaînes indépendantes et rend applicables les diagnostics inter-chaînes.

Les options qui ne décrivent pas MH sont sorties de son bloc :

- `exploration_resolution` prépare le problème temporel ;
- `posterior_draw_count` choisit le nombre de tirages utilisés dans les sorties ;
- `prior_option` exprime maintenant explicitement le choix scientifique du
  prior, y compris dans un workflow temporel.

### Algorithmes de calibration

`CalibrationMethod` était une classe abstraite mêlant quatre responsabilités :
liaison au problème, calcul, affichage et écriture. Elle a été supprimée.
`Simplex` et `MetropolisHastings` sont maintenant des classes indépendantes :

- elles reçoivent un `CalibrationProblem` par composition ;
- elles satisfont le `CalibrationAlgorithm` de façon structurelle ;
- l'affichage et l'écriture restent des services de `calibration.outputs` ;
- les méthodes relais `write_calibrated_lpm()`, `display_lpms()` et
  `write_results_spec()` n'existent plus.

Un `Protocol` sert uniquement à expliquer au vérificateur de types quelles
opérations sont attendues. Il n'ajoute aucun comportement et ne crée pas de
classe parent à l'exécution.

### Modèles inverse-gaussiens et alias locaux

La classe privée `_InverseGaussianLpmBase` ne partageait qu'un calcul de
quantile. Elle est remplacée par la fonction `inverse_gaussian_quantiles()`.
Les deux modèles héritent directement de `LpmScipy`, comme les autres lois
continues basées sur SciPy.

Les doubles noms locaux sans sémantique propre ont aussi été retirés :
`ROOT = REPO_ROOT`, `REPO_ROOT = SOURCE_REPOSITORY_ROOT` et
`FRACTION_COLUMNS = BIN_ORDER`. L'inventaire syntaxique ne trouve plus
d'affectation de ce type au niveau module dans le paquet `pyages`.

Le post-traitement HYP-26-0172 n'écrit plus simultanément `success_rate` et
`mean_acceptance_rate`, et ne traduit plus les anciens résumés mono-chaîne. Il
exige le schéma de résultat courant et échoue en nommant les champs manquants.

### Derniers adaptateurs de compatibilité actifs

La dernière passe a également supprimé les reliquats suivants :

- le sampler et Simplex utilisent uniquement `acceptance_rate` et
  `runtime_seconds` ; `success_rate` et `time_perform` ne sont ni écrits ni
  exposés par des propriétés de transition ;
- l'enregistrement détaillé d'une trajectoire bas niveau s'appelle
  `record_trajectory`. Le workflow décide séparément d'afficher ou non une
  figure avec `display_traj` ;
- les scripts scientifiques importent directement les diagnostics MCMC du
  cœur. La façade `scripts/common/mcmc_diagnostics.py`, qui réexportait ces
  fonctions sous un second chemin, est supprimée ;
- `posterior_draw_count` est maintenant le seul nom utilisé depuis le YAML
  jusqu'aux fonctions de sélection et de tracé ; l'ancien nom interne
  `lpm_number` n'est pas conservé ;
- une table de concentrations de référence doit contenir `observation_key`.
  L'appariement implicite par position, qui pouvait devenir faux après un tri,
  est supprimé ; un objet `Concentrations` reste accepté parce qu'il produit
  lui-même ces identifiants ;
- le générateur de l'audit final exige les champs courants `nsteps` et `chains`
  dans les manifestes et écrit `nsteps`. Il ne devine plus `mh_nsteps` et ne
  suppose plus silencieusement une chaîne ;
- le lanceur de matrice HYP-26-0172 accepte seulement `--nsteps` ; son alias
  `--mh-nsteps` est supprimé ;
- les trois expériences désactivées décrites comme des alias de `main_F09` ou
  `main_F11` ont été retirées de la matrice HYP-26-0172, avec leurs fichiers de
  configuration non référencés. Les exemples utilisent maintenant une
  expérience principale active ;
- `MHTarget`, adaptateur interne qui ne faisait que reconvertir le résultat de
  `PosteriorTarget` en tuple MH, est supprimé. Le sampler consomme directement
  la cible commune et garde cette conversion privée au plus près de son état
  de transition ;
- `get_lpm_class()`, projection interne de `get_lpm_definition()`, est supprimé.
  La CLI lit la classe depuis la définition résolue et il ne reste qu'une règle
  de découverte, de conflit et de chargement des modèles ;
- le contexte temporel validé garantit `run` et `tracers`. Le runner et la
  collecte de provenance lisent maintenant ces champs directement, sans valeur
  de repli construite par `getattr` pour un ancien contexte incomplet.

## Ce qui n'est pas un reliquat de compatibilité

Les relations entre classes Python ne sont plus un objectif de suppression en
elles-mêmes. Elles restent seulement lorsqu'elles portent un contrat actuel :

| Famille | Pourquoi elle reste |
|---|---|
| modèles Pydantic vers `BaseConfigModel` | Pydantic utilise cette classe de base pour appliquer validation stricte et refus des champs inconnus ; les petites bases dupliquées des configurations Ploemeur et Holten ont été supprimées au profit de cette base unique |
| modèles LPM vers `LpmBase` ou `LpmScipy` | il s'agit d'une vraie famille substituable utilisée par le registre et la convolution ; `LpmScipy` mutualise effectivement PDF, CDF, quantile, moyenne et écart-type |
| `Protocol` | contrat de typage structurel, sans héritage de comportement |
| exceptions vers `Exception`, `ValueError` ou `RuntimeError` | nécessaire pour permettre aux appelants d'intercepter une catégorie d'échec précise |
| `Enum`, `TypedDict`, `NamedTuple` | mécanismes standards de données et de typage, pas couches de compatibilité |
| `FrozenMapping` vers `Mapping` | fournit réellement le protocole complet d'une table immuable sérialisable |

Supprimer ces relations remplacerait un contrat explicite par des tests de type
manuels ou du code dupliqué. Ce serait une complication, pas une simplification.

Deux autres catégories restent volontairement présentes :

- les répertoires `archive/`, `docs/archive/`, les rapports datés et les scripts
  dont la finalité explicite est de comparer une campagne actuelle à une
  campagne passée constituent des **preuves scientifiques**. Ils ne sont pas
  chargés comme solutions de repli par le cœur ;
- les noms de canaux TracerLPM correspondent aux emplacements réellement
  imposés par le classeur externe. Ce sont des correspondances à la frontière
  d'un autre logiciel, pas des alias de l'API PyAges.

## Suite de l'audit de simplification

### Priorité 1 — achevée : unifier le dernier orchestrateur MH Ploemeur

`execute_mh_run()` est maintenant l'unique service qui construit les
répertoires de phases, appelle `MetropolisHastingsRunner`, écrit le résultat et
transforme un refus de qualification en erreur après conservation des preuves.
Le constructeur commun `build_mh_config()` accepte aussi la source de prior
empirique nécessaire à Ploemeur.

`PloemeurSingleRun` ne reproduit plus aucune de ces étapes. Il prépare le
problème scientifique, délègue l'exécution commune, puis produit seulement les
chroniques, histogrammes et comparaisons de prior propres au site.

### Priorité 2 — achevée : nettoyer la matrice d'étude courante

La matrice HYP-26-0172 ne contient plus les trois expériences désactivées qui
étaient qualifiées d'alias redondants. Les dix expériences restantes ont une
fonction scientifique distincte et une configuration directement référencée.

### Priorité 3 — achevée : découper les gros modules par responsabilité

- l'exécution d'un cas a été extraite de
  `sites/ploemeur/workflows/ploemeur_workflow.py` vers `single_run.py`. Le
  premier module est passé de 893 à 673 lignes et se concentre davantage sur
  la sélection et l'enchaînement des cas ;
- `pyages/config/models.py` est maintenant une façade d'import courte. Les
  contrôles de calibration partagés, le schéma mono-date et le schéma temporel
  résident respectivement dans `_models_calibration.py`,
  `_models_single_date.py` et `_models_temporal.py` ;
- les plus grandes fonctions de production sont actuellement les trois tracés
  `plot_observations_overview`, `plot_objective_solution_map` et
  `plot_single_date_model_space` (environ 120 lignes chacune).

Le découpage doit suivre les responsabilités et conserver les calculs
scientifiques visibles. Découper seulement pour réduire un compteur de lignes
créerait davantage de navigation sans rendre le code plus simple.

### Priorité 4 — en cours : traiter séparément les reproductions historiques

Les diagnostics figés de la Figure 4 se trouvent maintenant sous
`examples/natural/ploemeur_temporal/article_reproduction/diagnostics.py`.
L'ancien chemin n'est pas réexporté. Le nom du répertoire rend visible que ces
formules servent à retrouver un article et ne doivent pas être choisies pour un
nouveau workflow, qui utilise `pyages.calibration.methods.mh.diagnostics`.

Plusieurs générateurs de rapports scientifiques font entre 150 et 500 lignes
par fonction. Ils passent les contrôles de complexité actuels, car leur longueur
vient surtout d'étapes séquentielles. On peut extraire les lectures, calculs et
écritures répétées, mais il faut préserver la traçabilité d'une campagne. Cette
priorité vient après l'unification du code de production.

## Critères pour la prochaine itération

Une simplification sera retenue si elle enlève une source de vérité, une branche
d'exécution ou un vocabulaire concurrent. Elle ne sera pas retenue si elle ne
fait que déplacer le même état dans davantage de fichiers. Les tests devront
continuer à démontrer : validation stricte, problème frais par chaîne,
qualification avant regroupement et publication atomique des résultats.

## Validation

### Réaudit du 29 novembre 2026

- suite standard complète : **1 851 tests réussis et 22 ignorés** ;
- tests ciblés de la cible postérieure, des transitions MH, des propositions,
  des invariants d'état et de la CLI : **79 réussis** ;
- tests temporels ciblant les contrats de contexte et de traceurs :
  **17 réussis** ;
- contrats de documentation, d'API publique et de métadonnées :
  **46 réussis** ;
- Ruff : lint sans écart et format conforme pour **623 fichiers** ;
- Pyright : **0 erreur et 0 avertissement** ;
- documentation Sphinx reconstruite en mode strict, sans avertissement.

Les résultats ci-dessous documentent les validations antérieures de l'audit et
restent conservés comme historique.

Les contrôles ciblés de configuration, calibration, modèles IG, workflows et
profils Ploemeur passent. La validation finale donne aussi :

- Ruff : lint et format sans écart ;
- Pyright : 0 erreur et 0 avertissement ;
- inventaire des tests à jour ;
- suite standard complète : 1 665 tests réussis et 22 ignorés ;
- après le retrait final des trois entrées de matrice, les 47 tests ciblant
  l'étude Ploemeur, les scripts d'article et leurs contrats documentaires
  réussissent ;
- après l'unification finale de l'orchestrateur, 88 tests ciblés réussissent et
  2 tests extensifs sont ignorés dans le profil standard ;
- le smoke test extensif du workflow Ploemeur exécute réellement quatre chaînes
  puis publie leur résultat regroupé : 1 test réussi ;
- documentation Sphinx reconstruite en mode strict, sans avertissement.

La passe avec les cas extensifs activés a d'abord donné 1 678 réussites,
6 tests ignorés et 2 échecs. Les deux échecs provenaient exclusivement de
cellules de notebooks restées sur `write_calibrated_lpm` et `explo_res`. Après
leur migration vers `write_calibrated_result` et `exploration_resolution`, la
réexécution isolée des deux notebooks passe : 4 tests réussis, dont les deux
exécutions scientifiques complètes.

Le lanceur agrégé `check_dev full` s'arrête néanmoins à `pip check` dans
l'environnement utilisateur employé pour cet audit : un paquet global non
déclaré par PyAges, `sphinx-design 0.6.1`, est incompatible avec Sphinx 9.1.
Les dépendances directes déclarées par le projet passent leur contrôle de
métadonnées, et la documentation se construit effectivement avec Sphinx 9.1.
Le paquet global n'a pas été désinstallé, car il peut appartenir à un autre
projet ; un environnement virtuel neuf installé avec les contraintes PyAges ne
contient pas cette dépendance étrangère.

## Clôture du chapitre — 29 novembre 2026

L'inventaire final trouve 75 classes avec une base explicite dans `pyages` :
28 modèles de configuration Pydantic, 15 `Protocol`, 16 exceptions, 14 classes
de la famille LPM et 2 interfaces standard (`Mapping` et `Enum`). Il ne reste
aucune autre hiérarchie métier. Supprimer l'une de ces relations retirerait un
contrat courant ou réintroduirait de la duplication.

La dernière passe a donc porté sur la lisibilité plutôt que sur le nombre de
classes :

- les quatre modèles LPM qui appelaient directement `LpmBase.__init__()`
  utilisent maintenant `super().__init__()` ;
- le sampler consomme directement `PosteriorTarget` : l'adaptateur privé
  `_sampler_target.py` et son tuple relais ont été supprimés sans modifier les
  trajectoires seedées ;
- le registre n'expose plus le relais interne `get_lpm_class()` ; les appelants
  utilisent la définition résolue, qui conserve aussi la provenance du plugin ;
- les workflows mono-date lisent directement `SingleDateLpmCfg.directory_override` ;
  les quatre replis `getattr` destinés aux anciens doubles de test ont disparu ;
- `pyages.config.models` reste l'unique façade publique, mais ses 593 lignes ont
  été réparties entre trois modules internes portant chacun une responsabilité
  de configuration explicite ;
- le manifeste temporel publie toujours les calibrations effectivement
  sélectionnées, même lorsque la section `run` provient des valeurs par défaut ;
- `write_reports()` dans la campagne hors Ploemeur est passé de 373 à 46 lignes
  en séparant collecte JUnit, variabilité inter-seed et rédaction des trois
  produits scientifiques ;
- `analyze()` dans la qualification des proposals est passé de 240 à 38 lignes,
  et `write_report()` de 226 à 159 lignes. Les fonctions extraites restent dans
  le même script et portent le nom du calcul ou du produit qu'elles réalisent.

Deux contrats historiques publiés sont volontairement conservés sur la branche
`release/1.0.2` :

- `InversionResult.summary()` expose encore `obj_function` comme alias de
  `normalized_residual_rms`. Cet alias est ambigu par rapport à
  `objective_value` et devra disparaître lors d'une version incompatible ;
- le workflow temporel conserve son emplacement historique pour les artefacts
  MH et sa règle automatique `nsteps / 50` lorsque
  `posterior_draw_count: 0`. Les modifier maintenant casserait des résultats et
  configurations reproductibles sans simplifier le calcul scientifique.

Les comparateurs de campagnes peuvent également conserver des alias de noms de
stages anciens : leur rôle explicite est de lire des preuves historiques, et
ils ne sont jamais chargés par les workflows de production.

La validation de clôture donne 1 851 tests standard réussis et 22 ignorés. Le
test extensif temporel exécute réellement le pilote, les chaînes, les
diagnostics et le regroupement multichaîne : 1 test réussi. Les 623 fichiers
contrôlés par Ruff sont formatés et sans erreur, Pyright ne rapporte ni erreur
ni avertissement, les règles de dépendances architecturales passent et Sphinx
reconstruit la documentation en mode strict sans avertissement.

Ce chapitre est clos. Une future modification n'est justifiée que si elle
supprime une branche d'exécution, une source de vérité ou un vocabulaire
concurrent. La réduction d'un compteur de lignes, à elle seule, ne constitue
plus un motif de refactoring.

### Lot de clôture final

La façade de configuration a ensuite été découpée selon les responsabilités
déjà identifiées, les quatre replis mono-date ont été supprimés et la
préparation privée des cibles MH de test a été concentrée dans un support
unique. Les accès privés restants servent à vérifier directement les invariants
de transition, de proposition et de prior ; ils ne justifient pas une API de
production supplémentaire.

La validation finale de ce lot donne **1 895 tests réussis et 22 ignorés**. Le
sous-ensemble configuration, architecture, API, calibration et workflows donne
**663 réussites et 4 tests ignorés**. Ruff et Pyright passent sur les 25 fichiers
du lot ; le contrôle élargi valide aussi le lint et le format des **216 fichiers**
du paquet et de ses tests calibration/configuration/workflows, ainsi que tout
le paquet `pyages` avec Pyright. Sphinx reconstruit les 143 pages en mode strict
sans avertissement. Cette dette interne est donc close ; seuls les deux contrats
historiques explicitement différés ci-dessus restent à traiter lors d'une
future version incompatible.
