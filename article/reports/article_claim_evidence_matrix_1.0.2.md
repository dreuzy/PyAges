# Matrice affirmation–preuve pour l'article — campagne 1.0.2

Date de préparation : 29 novembre 2026

Ce document est le support de rédaction de la campagne finale. Il ne modifie
ni les sorties de calcul ni leur provenance. Toute valeur destinée au
manuscrit doit être reprise depuis le paquet figé :
`C:\pyages-runs\article-1.0.2\article_package`.

## Référence de la campagne

- version et tag : `1.0.2` ;
- commit : `54fc246d2370f7bdc7dadef94ed1a8765c957499` ;
- neuf étapes de campagne validées ;
- 104 artefacts éditoriaux enregistrés dans le manifeste du paquet ;
- 3 031 fichiers scientifiques enregistrés dans le manifeste de l'archive ;
- seuils MCMC : `split-Rhat < 1.01` et ESS bulk/tail `>= 300`.

Les statuts employés ci-dessous ont le sens suivant :

- **citable** : fait quantitatif directement utilisable ;
- **contrôle** : preuve de qualité à résumer dans les méthodes ou le
  supplément, mais qui n'est pas un résultat scientifique à elle seule ;
- **décision d'auteur** : résultat quantifié dont l'interprétation ou la
  portée doit être arrêtée par les auteurs.

## Matrice principale

| ID | Statut | Affirmation ou question scientifique | Preuve quantitative finale | Destination proposée | Source primaire | Garde-fou de rédaction |
| --- | --- | --- | --- | --- | --- | --- |
| REP-01 | contrôle | La campagne et ses livrables sont traçables et intègres. | 9/9 étapes valides ; 104 artefacts éditoriaux ; 3 031 fichiers scientifiques archivés. | Méthodes, Code and data availability | `campaign_manifest.json`, `provenance/article_package_manifest.json`, `ARCHIVE_MANIFEST.json` | Ne pas présenter les durées d'exécution comme un benchmark. |
| NUM-01 | citable | Le calcul forward satisfait le contrat numérique indépendant versionné. | 270/270 cas qualifiés : 237 concentrations significatives et 33 proches de zéro ; 0 cas invalide ou en échec ; consommation maximale du budget de tolérance : 0,546. | Résultats, §3 ; supplément S1 | `diagnostics/supplement_s1_forward_summary.json`, `supporting_data/supplement_s1_forward_results.csv` | Citer le contrat à deux régimes ; ne pas interpréter les grandes erreurs relatives symétriques près de zéro sans l'erreur absolue. |
| CROSS-01 | citable | Les deux outils terminent le plan de comparaison apparié. | 480/480 succès PyAges et 480/480 succès TracerLPM, sur 48 groupes EPM/DM. | Résultats, §3.1 ; Table 3 | `tables/table3_pyages_tracerlpm_cases.csv`, `tables/table3_pyages_tracerlpm_summary.json` | Le plan emploie toujours quatre traceurs ; aucune suppression de traceur n'est testée. |
| CROSS-02 | décision d'auteur | L'accord entre outils dépend des cas difficiles et des contacts avec les bornes. | Différence absolue médiane de `tau` : 0,513 an ; RMSE inter-outils : 13,786 ans ; contacts avec une borne : 128 PyAges, 77 TracerLPM. | Résultats puis Discussion | `tables/table3_pyages_tracerlpm_cases.csv`, `reports/00_pyages_tracerlpm.md` | Ne pas classer globalement les outils à partir des agrégats ; commenter les groupes et les bornes. |
| SYN-01 | contrôle | Tous les cas synthétiques shifted-exponential utilisés dans la Figure 2 et la Table 4 ont convergé. | 19/19 cas ; split-Rhat maximal 1,00382 ; ESS minimal 510,96 ; le cas 10 a été prolongé à 20 000 pas par chaîne. | Méthodes et supplément ; une phrase dans les Résultats | `diagnostics/shifted_exponential_convergence.csv`, `reports/01_shifted_exponential.md` | La convergence valide l'échantillonnage, pas l'identifiabilité séparée de `mu` et `t0`. |
| SYN-02 | citable | Les valeurs vraies sont couvertes par les distributions postérieures des expériences synthétiques. | Pour `mu`, `t0` et MTT : cible dans q2,5–q97,5 pour 19/19 cas et dans q10–q90 pour 18/19 cas. Erreurs absolues médianes des médianes postérieures : 1,672 an (`mu`), 0,570 an (`t0`) et 0,469 an (MTT). | Résultats, §3.2 ; Figure 2 et Table 4 | `tables/table4.csv`, `tables/shifted_exponential_posterior_summaries.csv` | Les concentrations synthétiques ne comportent pas de bruit ajouté ; parler d'inclusion des cibles, pas d'une couverture fréquentiste générale. |
| HOLT-01 | contrôle | Les postérieurs Holten H4 sont exploitables. | 7/7 puits convergés ; split-Rhat maximal 1,00768 ; ESS minimal 406,39. | Méthodes et supplément | `diagnostics/holten_h4_convergence.csv`, `reports/02_holten_h4.md` | Mentionner les chaînes à 20 000 pas et les propositions de secours documentées pour 73-29 et 85-34. |
| HOLT-02 | citable | PyAges reproduit étroitement les fractions H4 publiées par Visser. | 28/28 fractions avec erreur absolue <= 0,02 ; MAE 0,00545 ; RMSE 0,00705 ; maximum 0,01799. | Résultats, §4.1 ; Figure 3 | `tables/holten_visser_vs_pyages.csv`, `reports/02_holten_h4.md` | Employer « accord avec les fractions publiées », pas « validation universelle » du modèle H4. |
| HOLT-03 | décision d'auteur | La sensibilité au prior Holten est quantifiée et ne produit pas de rupture manifeste de l'accord global. | Prior Dirichlet : 7/7 puits convergés, split-Rhat maximal 1,00555, ESS minimal 730,57. Écart absolu médian entre médianes de fractions : 0,00571 ; maximum : 0,02141. MAE vs Visser : 0,00745 contre 0,00545 pour le prior canonique. | Une phrase en Résultats ; Figure C1 et détails en supplément | `tables/holten_prior_robustness_fractions.csv`, `diagnostics/holten_prior_global_metrics.csv` | Les écarts relatifs à la largeur postérieure peuvent être importants pour des fractions proches de zéro ; éviter « insensible au prior ». |
| PLO-01 | décision d'auteur | Pour F09, la série complète contraint une solution plus jeune que la fenêtre 2014–2015 calibrée indépendamment. | `t50` médian 4,182 ans [1,535 ; 8,084] pour la série complète contre 13,293 ans [6,210 ; 20,276] pour la fenêtre indépendante. | Résultats, §4.2 ; Figure 4 | `tables/ploemeur_shifted_exponential_summary.csv`, `supporting_data/figure4_prediction_intervals.csv` | Les nombres d'observations et les protocoles diffèrent ; ne pas attribuer tout l'écart à la seule longueur de la série. |
| PLO-02 | citable | La convergence de F11 shifted-exponential ne correspond pas à un bon ajustement. | Série complète : `t50` médian 85,384 ans, `sqrt(J/m)=4,256` ; RMSE normalisées CFC-11/CFC-12/CFC-113 : 4,073/4,402/4,294. | Résultats, §4.2 ; Figure 4 et Discussion | `tables/ploemeur_shifted_exponential_summary.csv`, `diagnostics/ploemeur_tracer_fit.csv` | Conserver explicitement la discordance ; ne pas écrire que les quatre calibrations ajustent bien les observations. |
| PLO-03 | contrôle | Le modèle IG physique et son implémentation numérique ont été vérifiés sur la campagne finale. | 6/6 ensembles convergés ; split-Rhat maximal 1,00475 ; ESS bulk/tail minimaux 863,17/364,67. F09 série complète a nécessité 82 000 états retenus par chaîne. Écart maximal d'équivalence des concentrations : `9,805e-13` pptv. | Méthodes et supplément | `tables/ploemeur_ig_stabilized.csv`, `diagnostics/ig_*_convergence.csv`, `diagnostics/ploemeur_ig_distribution_equivalence.csv` | L'équivalence des implémentations n'est pas une validation indépendante des hypothèses physiques. |
| PLO-04 | décision d'auteur | Les âges F11 dépendent fortement du choix de LPM et du conditionnement. | Fenêtre 2014–2015 : `t50` médian 98,667 ans avec IG conditionné contre 57,404 ans avec shifted-exponential indépendant. Séries complètes : 97,446 ans avec IG contre 85,384 ans avec shifted-exponential, ce dernier ajustant mal les traceurs. | Discussion ; tableau de sensibilité en supplément | `tables/ploemeur_ig_stabilized.csv`, `tables/ploemeur_shifted_exponential_summary.csv`, `reports/04_ploemeur_ig_stabilized.md` | Les workflows conditionné et indépendant ne sont pas strictement équivalents ; ne pas transformer cette comparaison en classement des modèles. |
| PLO-05 | contrôle | Les prédictions postérieures Ploemeur préservent les corrélations entre paramètres. | Pairing ligne par ligne vérifié pour les trois traceurs et les deux puits. | Méthodes ou supplément | `diagnostics/ploemeur_pairing_effect.csv`, `supporting_data/figure4_rowwise_predictions.csv.gz` | Préciser que `mu` et `t0` ne sont jamais recombinés à partir de leurs marginales. |

## Squelette de la section Résultats

### 3. Qualification et validation numérique

1. **Qualification forward indépendante** — présenter le contrat versionné et
   le résultat 270/270 (NUM-01), puis renvoyer les détails par famille au
   supplément S1.
2. **Comparaison PyAges–TracerLPM** — annoncer les 480 paires réussies
   (CROSS-01), puis montrer que les écarts se concentrent dans les situations
   difficiles ou bornées (CROSS-02). La Table 3 doit porter l'analyse par
   groupe, pas un classement global.
3. **Expérience synthétique shifted-exponential** — donner d'abord l'inclusion
   des valeurs vraies et les erreurs des médianes (SYN-02), puis seulement la
   phrase de contrôle de convergence (SYN-01). Figure 2 et Table 4 constituent
   les preuves principales.

### 4. Applications aux données publiées et de terrain

1. **Holten H4** — présenter l'accord aux 28 fractions de Visser (HOLT-02).
   Résumer la convergence en une phrase (HOLT-01) et déplacer les diagnostics
   complets au supplément.
2. **Ploemeur shifted-exponential** — séparer clairement F09, qui montre le
   contraste série complète/fenêtre (PLO-01), et F11, qui révèle une
   incompatibilité d'ajustement malgré la convergence (PLO-02).
3. **Robustesse** — traiter le prior Holten dans la Figure C1 (HOLT-03) et la
   comparaison IG/shifted dans la discussion de la dépendance structurelle
   (PLO-03 et PLO-04).

## Décisions scientifiques à prendre avant la prose finale

- choisir si l'écart PyAges–TracerLPM est commenté par modèle, par bruit, par
  âge vrai ou par contact avec les bornes ;
- fixer la formulation de l'identifiabilité de `mu`, `t0` et MTT dans les cas
  synthétiques ;
- décider si la sensibilité Holten autorise le terme « robuste » ou seulement
  « sensibilité limitée dans l'expérience réalisée » ;
- arrêter le message scientifique de F11 : inadéquation du
  shifted-exponential, information insuffisante des CFC, ou dépendance au LPM ;
- décider si la comparaison IG/shifted reste en supplément ou devient un
  résultat central de la discussion.

## Suivi immédiat

- [x] Figer les sources quantitatives de la campagne 1.0.2.
- [x] Relier chaque affirmation à un artefact primaire.
- [x] Préparer le squelette de la section Résultats.
- [ ] Valider les cinq décisions scientifiques ci-dessus avec les auteurs.
- [x] Préparer les légendes autonomes des Figures 2–4 et C1, ainsi que des
  Tables 3–4 (`article_caption_drafts_1.0.2.md`).
- [x] Préparer un premier texte anglais de la section Résultats
  (`article_results_draft_1.0.2.md`).
- [ ] Reporter les valeurs validées dans le manuscrit.
- [ ] Effectuer la vérification croisée finale manuscrit–CSV–figure.
