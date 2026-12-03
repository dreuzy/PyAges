# Intégration des retours de Sarah Leray dans PyAges 1.1

Cette note sert de consigne à la prochaine révision suivie du manuscrit. Elle
part de la r054 et transpose les retours de Sarah Leray sur sa copie annotée de
la r047. Les formulations anglaises ci-dessous donnent le texte à intégrer.
Les modifications concernent le résumé, l’introduction, la section 2 et
l’ouverture de la section 5.2.

## Base de travail

- Manuscrit cible dans le dépôt
  `.artifacts/manuscript-review/reviewer-response-2026-11-28/10_working/PyAges_GMD_revision_1.1_tracked_r054.docx`.
- SHA-256 de la r054
  `FF6199A90B8B086B2360D2252C5814DC221C9F8E2C427A79A7FB6587F63CDED2`.
- Copie de Sarah, pour référence
  `C:/Users/dreuzy/AppData/Local/Temp/PyAges_GMD_revision_1.1_tracked_r047.docx`.
  Les modifications ci-dessous sont spécifiées sur la r054 et peuvent être
  appliquées si cette copie temporaire a expiré.
- Enregistrer la révision dans une nouvelle copie suivie, r055 si ce numéro est
  disponible. Conserver la r054 comme base et utiliser l’identité `Authors` et
  la convention de suivi sélectif des révisions récentes.

## Résumé

1. **Fiabilité du calcul.** Conserver l’ouverture de la r054, qui présente
   PyAges comme un outil de comparaison systématique des choix de modélisation
   et de vérification de la précision numérique au sein d’un workflow
   reproductible. Voir [le texte complet validé](r054_abstract_revision_1.1.md).
2. **Masses de Dirac.** Remplacer la phrase qui commence par
   « Its modular design separates tracer definitions and LPMs » par les deux
   phrases suivantes. Conserver ensuite la présentation des trois niveaux
   d’évaluation et leurs résultats.

   > Its modular design separates tracer definitions and LPMs from the convolution step. The convolution uses a CDF–partial-first-moment formulation for continuous distributions and evaluates Dirac masses directly at their transit times.

## Introduction

### Définition des LPM et découpage

Dans le paragraphe qui commence par « Lumped-parameter models (LPMs)
represent groundwater flow and mixing », remplacer la première phrase par
celle-ci et conserver les références au même endroit.

> Lumped-parameter models (LPMs) use transit-time distributions (TTDs) defined by a small set of parameters to represent groundwater flow and mixing under simplified hydrogeological assumptions (Małoszewski and Zuber, 1982, 1985).

Commencer un nouveau paragraphe à « Historically, many practical
implementations ». Cela sépare la présentation scientifique des LPM de
l’historique des outils. Le paragraphe qui commence par « Several recent
Python packages » conserve sa place.

### Traceurs et exemple de la silice

Supprimer de l’introduction la phrase « PyAges considers conservative tracers
and tracers whose simple production or loss kinetics are specified
independently. » La section 2.2.2 précise déjà les cinétiques prises en charge
et leur place dans la définition du traceur.

Déplacer aussi la phrase suivante sur la silice dissoute vers la fin du
premier paragraphe de **2.2.2 Tracer framework and extensibility**. La placer
après la présentation de l’équation (2) et avant la phrase « This interface
isolates tracer-specific assumptions ». Cette localisation explicite le lien
avec les cinétiques décrites dans ce paragraphe.

> The same representation can in principle be applied to non-conventional geochemical proxies, such as dissolved silica, when their evolution during transport is adequately described by these production or loss laws (Marçais et al., 2018).

### Présentation de PyAges et articulation des trois apports

Garder le titre « PyAges v1.1: an extensible Python toolkit for inferring
groundwater transit-time distributions from environmental tracers ». Ajouter
l’intégration dans une chaîne de valeur scientifique aux usages déjà
présentés. Le cas concret est une chaîne qui prépare les données de traceurs,
appelle PyAges et exploite les concentrations simulées ou les échantillons
de la distribution a posteriori.

Dans l’avant-dernier paragraphe, après la présentation de PyTracerLab, rétablir
le renvoi aux éléments comparatifs versionnés.

> Appendix G summarises the documented scope of PyAges, PyTracerLab, and TracerLPM.

Dans le dernier paragraphe, conserver la première phrase approuvée sur
l’architecture et la dernière phrase qui annonce les évaluations. Remplacer
la phrase intermédiaire « This flexibility requires mobilizing robust
numerical methods for both the forward and inverse problems » par les
deux phrases centrales du paragraphe complet suivant.

> To provide the flexibility required throughout tracer inference, PyAges proposes a modular architecture in which tracer inputs, transit-time models, and inversion settings can be changed independently. Deterministic calibration and Bayesian sampling use the same CDF–partial-first-moment forward calculation. PyAges can also be called from Python or the command line within a larger workflow that prepares tracer inputs and uses simulated concentrations or posterior samples in subsequent analyses. In the following sections, we describe the architecture and numerical methods and assess the robustness of the workflow across a wide range of synthetic cases and applications to natural groundwater systems.

L’architecture décrit ce qu’on peut changer indépendamment. La formulation de
convolution désigne le calcul direct commun et le passage sur la calibration
explique comment ce calcul est réutilisé. Le rôle de la chaîne pilote et les
diagnostics de convergence sont développés dans les méthodes. Dans
l’introduction, la portée de l’argument est la réutilisation du calcul et son
intégration à une analyse plus large.

## Méthodes

### Équation 1

Dans l’équation Word native, placer l’intégrande complet
`c_T(t − τ, τ) p(x, τ) dτ` dans le bloc `m:nary/m:e` de l’intégrale. Dans la
r054, seul `c_T` se trouve dans ce bloc, même si les caractères suivants
s’affichent à sa droite. Dans la copie de Sarah, ils appartiennent tous au
bloc intégrande. Conserver la numérotation (1), les bornes, les notations et
le renvoi existants. La modification porte sur la structure de l’objet
équation.

### Plan de la section 2

Après **2.2.3 LPM framework and extensibility**, insérer le titre de niveau 2
**2.3 Convolution and calibration framework**. Placer sous ce titre les deux
sous-sections contiguës, dans leur ordre actuel.

- **2.3.1 CDF–partial-first-moment product integration**, anciennement 2.2.4.
- **2.3.2 Calibration**, anciennement 2.2.5.

Remplacer le paragraphe d’ouverture de *Models and methods* par cette annonce
du plan. La figure 1 reste dans la section d’architecture.

> This section first introduces the lumped-parameter representation of tracer transport and the Bayesian formulation of the inverse problem. It then describes the software architecture and the interfaces for tracers and LPMs, followed by the numerical methods used for convolution and calibration.

Mettre à jour le renvoi qui suit l’équation (1) et celui qui ouvre l’annexe A,
de **2.2.4** à **2.3.1**. Vérifier les autres renvois et la numérotation
après mise à jour des champs Word. Le renvoi à la calibration bayésienne
théorique vise toujours **2.1.2**.

### Explication de la convolution

Pour une date de prélèvement `t` fixée, `τ` est l’âge de l’eau et
`t − τ` la date de recharge. La fonction
`K(τ) = c_T(t − τ, τ)` décrit la réponse du traceur en fonction de l’âge,
en tenant compte du signal à la recharge et des transformations en transit.
`p(x, τ)` décrit la distribution des âges. Le maillage sert à représenter les
variations de `K`. Sur un intervalle `[a, b]`, la différence de CDF
`F(b) − F(a)` donne la fraction d’eau dont l’âge appartient à cet intervalle.
Si la réponse est constante, la contribution est cette fraction multipliée
par la réponse. Si la réponse est affine, on ajoute la contribution de la
pente en la multipliant par l’incrément du moment `M(b) − M(a)`, recentré
sur `a`. Le calcul
reste exact pour une réponse affine, même si le pic de densité est plus
étroit que le pas. Une transformation telle que la décroissance peut
imposer un raffinement de la réponse du traceur. Le traitement au point
milieu s’applique aux intervalles retenus dont la courbure dépasse le
critère de linéarité.

Appliquer trois retouches ciblées à **2.3.1**.

1. Remplacer les deux premiers paragraphes, avant l’équation (6), par le
   paragraphe suivant. Garder les symboles en équations natives Word avec
   les conventions typographiques de la section.

   > PyAges evaluates the convolution in Eq. (1) by piecewise-linear product integration (Sloan and Smith, 1982). For a fixed sampling time t, let K(τ) = c_T(t − τ, τ) denote the tracer response for water with transit time τ. The age grid resolves variation in K(τ). Within each interval, PyAges uses the cumulative distribution function and partial first moment of the LPM to integrate the local tracer-response approximation. The same calculation applies to narrow, shifted, or multimodal age distributions.

2. Conserver les équations (6) à (8) et l’explication de l’exactitude
   pour une réponse affine, puis le traitement des masses de Dirac et des
   modèles mixtes. L’équation (1) présente la convolution théorique et
   l’annexe A précise la fenêtre d’intégration effectivement couverte.
3. Dans le dernier paragraphe de la sous-section, ajouter l’exemple de
   la décroissance à la phrase sur les transformations. Employer
   « When tracer transformations such as radioactive decay introduce
   additional nonlinearity » et conserver la suite de la phrase, puis le
   passage précisant que la grille est construite une fois par paire
   traceur–date et réutilisée pendant la calibration. La réutilisation de la
   grille donne le mécanisme de calcul concret. La section 2.3.2 conserve
   l’explication de la chaîne pilote, des chaînes de production et des
   diagnostics.

## Discussion

Dans **5.2 Fit, identifiability, and uncertainty**, remplacer la première
phrase, qui oppose deux questions et emploie « conclusions », par le texte
suivant.

> Uncertainty analysis helps identify which properties of the transit-time distribution are constrained across parameter combinations compatible with the tracer observations.

Conserver la phrase suivante sur le résidu et l’exemple où μ et t₀ se
compensent, tandis que leur somme, le temps moyen de transit, est mieux
contrainte. Cela donne un sens précis à « properties » dans le commentaire
de Sarah et limite la retouche à une phrase.

## Annexes B et G

Dans l’annexe B, la marque de Sarah est sur **B3**, première ligne, cinquième
colonne, « Median absolute error L1 / L2 ». Le tableau B1 présente les
contrôles à 0 % de bruit ajouté. La figure B1 visualise la comparaison
appariée L1/L2. Le tableau B3 résume cette comparaison sur 480 cas
synthétiques PyAges. Chaque cas est calibré avec les deux objectifs relatifs.
La colonne annotée donne les deux médianes de l’erreur absolue de récupération
du paramètre par rapport à la valeur connue, dans l’ordre L1 puis L2.
Par exemple, « 2.131 / 1.792 yr » donne les erreurs médianes sur l’âge moyen,
respectivement après calibration L1 et L2. Les colonnes de gauche donnent les
effectifs appariés et la dernière colonne donne la valeur p ajustée.

Le **tableau G1** compare les capacités et la qualification documentées de
PyAges 1.1, PyTracerLab 0.2.9 et TracerLPM 1.1.0. Dans B3 et G1, les marques de
Sarah portent sur la langue de vérification Word. L’en-tête de B3 est marqué
`es-ES` et les cellules concernées de G1 `en-GB`. Conserver les libellés, les
valeurs et les conclusions de la r054. Si une harmonisation de langue est
effectuée pendant la révision, appliquer la langue de vérification du
manuscrit, y compris à l’en-tête de B3.

## Vérification de la révision

- Comparer la vue acceptée avant et après sur les passages ciblés. Vérifier
  le maintien des références, des effectifs, des valeurs des tableaux et de
  la numérotation des équations.
- Vérifier dans l’équation (1) que l’intégrande complet est contenu dans
  l’intégrale. Contrôler le plan de la section 2 et les renvois vers 2.3.1.
- Ouvrir la nouvelle révision dans Word, contrôler la lisibilité et le suivi.
  Consigner le nom du fichier produit et les contrôles réalisés.
