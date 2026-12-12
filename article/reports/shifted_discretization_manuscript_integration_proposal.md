# Archive de la proposition d’intégration du benchmark de discrétisation

> **Document remplacé.** Le texte retenu, nettoyé des variantes et prêt à être
> modifié directement, se trouve dans
> [`shifted_discretization_manuscript_integrated.md`](shifted_discretization_manuscript_integrated.md).
> Le contenu ci-dessous est conservé uniquement comme historique des choix
> éditoriaux.

## Statut du document

Document de travail destiné à préparer :

- la réponse au Reviewer 2, Major Comment 2 ;
- les ajouts au texte principal ;
- une nouvelle section A3 dans l’Appendix A ;
- la sélection des figures et tableaux.

Les textes proposés pour l’article et la réponse au reviewer sont en anglais.
Les commentaires éditoriaux restent en français. Les numéros de sections et de
figures devront être adaptés à la version finale du manuscrit.

**Choix éditorial arrêté.** La section 12 contient la version resserrée prête à
transférer dans le manuscrit. Elle remplace, en cas de divergence, les variantes
conservées dans les sections 3 à 11. Le texte principal reçoit un intertitre court
dans la section 3, sans nouvelle sous-section numérotée. L’Appendix A reçoit deux
sections distinctes mais compactes : A3 pour expliquer le cas de
l’exponentielle décalée et A4 pour délimiter les régimes observés dans les 12
familles continues.

### Avertissement sur les valeurs de temps

Les résultats d’exactitude et de résolution sont stabilisés dans les artefacts
actuels. Les valeurs de temps doivent en revanche être considérées comme
**provisoires** jusqu’à la prochaine exécution complète :
`same_tolerance_costs.csv`, `adaptive_tolerance_timings.csv` et
`pyages_hot_path_audit.csv` sont plus récents que `REPORT.md`, `summary.json` et
`manifest.json`. Les tableaux ci-dessous utilisent les CSV les plus récents,
mais les phrases correspondantes devront être resynchronisées après la
régénération atomique de l’ensemble du dossier de résultats.

## 1. Décision éditoriale proposée

Le benchmark ne doit pas être présenté comme une simple vérification
supplémentaire. Il apporte une réponse quantitative à la question du reviewer :
dans quelles conditions la formulation CDF–partial-first-moment apporte-t-elle
un avantage pratique en exactitude, en régularité numérique ou en coût ?

La distinction proposée est la suivante :

- **Appendix A2 — verification:** la campagne à 270 cas vérifie que
  l’implémentation résout correctement les équations sur quatre familles
  classiques de LPM ;
- **Appendix A3 — demonstrated numerical benefit:** la nouvelle comparaison
  montre un bénéfice précis pour des distributions étroites dont l’âge de
  départ varie pendant la calibration.

Répartition recommandée :

| Emplacement | Contenu |
|---|---|
| Methods, fin de la présentation CDF–PFM | Deux ou trois phrases annonçant la comparaison ciblée |
| Section 3, avant le premier benchmark inverse | Un paragraphe de résultats numériques et éventuellement une figure |
| Discussion, section sur les comparaisons contrôlées | Interprétation pour l’optimisation, le MCMC et la flexibilité du code |
| Appendix A3 | Protocole, résultats complets, coût, domaine de validité et reproductibilité |

Dans les versions intermédiaires, la Discussion correspondante a été numérotée
5.1 puis 5.3. Il est préférable de viser son titre plutôt que son numéro.

## 2. Terminologie retenue

Termes recommandés :

- `targeted comparison of discretization methods`, plutôt que `stress test` ;
- `an exact analytical result for a linear tracer response`, plutôt que
  `closed-form case` ;
- `minimum transit time` pour le paramètre de décalage de l’exponentielle, ou
  `lower age limit` dans un contexte plus général, plutôt que `support boundary`
  ou `the age at which the distribution begins` ;
- `narrow distributions`, défini comme des distributions concentrant
  l’essentiel de leur probabilité sur une durée courte par rapport à la
  variation temporelle de la réponse du traceur.

La comparaison avec Simpson doit toujours être décrite comme une comparaison
avec une **fixed regular grid that is not adjusted to the starting age of the
distribution**. Elle ne démontre pas une faiblesse générale de la méthode de
Simpson.

## 3. Réponse proposée au Reviewer 2, Major Comment 2

### Version développée

> We agree that verification alone does not demonstrate practical added value.
> We therefore added a targeted comparison of discretization methods for narrow
> shifted-exponential distributions. PyAges was compared with an exact
> analytical result for a linear tracer response, adaptive quadrature for
> CFC-11, and Simpson integration on fixed regular grids.
>
> With a fixed grid, the computed concentration can depend strongly on where
> the starting age of the distribution falls between the grid nodes. For narrow
> distributions, this produced large errors and artificial oscillations. For
> an exponential scale of 0.1 yr, reducing the largest error over the tested
> grid positions to approximately 1%, 0.1%, and 0.01% required about
> \(5\times10^4\), \(6\times10^5\), and \(5\times10^6\) Simpson intervals,
> respectively.
>
> In the current timing results, the prepared CDF–partial-first-moment
> calculation was approximately 6, 70, and 600 times faster at these three
> accuracy levels, and about twice as fast as adaptive quadrature on the test
> machine. These values must be updated from the final synchronized run. The
> implementation- and hardware-dependent timings are indicative of the
> potential gains when a conventional grid would otherwise need to be very
> fine; they are not general speedup factors.
>
> The comparison directly tests only the shifted-exponential distribution. It
> demonstrates a numerical benefit for one representative difficult case, but
> does not rank PyAges against other software packages and does not establish
> that the same gain applies to every LPM. The experimental design, complete
> results, timing protocol, and limitations are reported in Appendix A3.

### Version courte

> We agree that verification alone does not demonstrate practical added value.
> We therefore added a targeted comparison of discretization methods for narrow
> shifted-exponential distributions. With a fixed regular grid, the result can
> depend strongly on where the distribution begins relative to the grid nodes,
> producing large errors and artificial oscillations. For an exponential scale
> of 0.1 yr, Simpson integration required tens of thousands to several million
> intervals as the target error decreased from 1% to 0.01%. After preparation,
> the CDF–partial-first-moment calculation was roughly one to almost three
> orders of magnitude faster at comparable accuracy and about twice as fast as
> adaptive quadrature on the test machine. These results identify a
> practical benefit for the tested narrow shifted distributions without ranking
> PyAges against other software packages.

### Modifications nécessaires dans la réponse existante

La réponse actuelle indique que la campagne à 270 cas ne mesure pas la vitesse
et qu’aucune campagne numérique supplémentaire n’a été nécessaire. Après
intégration de ce travail, il faut :

1. conserver l’affirmation selon laquelle **la campagne à 270 cas** ne mesure
   pas la vitesse ;
2. ajouter que **la nouvelle comparaison ciblée** mesure le coût répété à
   précision comparable ;
3. supprimer `No additional numerical campaign was required` ;
4. remplacer l’absence générale de revendication de performance par une
   revendication limitée aux méthodes, distributions et paramètres testés.

## 4. Ajout proposé aux Methods

### Emplacement

À la fin de la sous-section présentant la formulation
CDF–partial-first-moment, après les équations d’intégration par intervalle et le
renvoi vers Appendix A1.

### Texte proposé

> We additionally evaluated the numerical behavior of the continuous
> convolution operator for narrow shifted distributions. The comparison used
> an exact analytical result for a linear tracer response, fixed-grid Simpson
> integration, and an independent adaptive reference computed with
> `scipy.integrate.quad`. The adaptive algorithm evaluates the product of the
> tracer response and the transit-time density at selected ages, estimates the
> integration error, and adds evaluation points where needed. Because the
> linearly interpolated CFC-11 history can change slope at each input-data
> date, the corresponding ages were supplied as mandatory interval limits;
> adaptive refinement was then performed within each interval. Exponential
> scales from 0.02 to 2 yr and minimum transit times from 20 to 25 yr were
> tested. The complete numerical design is reported in Appendix A3.

### Variante plus courte

> We additionally compared the CDF–partial-first-moment calculation with
> analytical and adaptive references and with fixed-grid Simpson integration
> for narrow shifted distributions. The complete design is reported in
> Appendix A3.

Le texte principal ne doit pas détailler ici les nombres de phases, les temps
ou les extrapolations. Ces éléments appartiennent à l’annexe.

## 5. Ajout proposé à la section 3 — Numerical verification

### Texte proposé

> A separate comparison examined numerical behavior for narrow
> shifted-exponential distributions. Across exponential scales from 0.02 to
> 2 yr, no PyAges discrepancy exceeded the requested tolerance of the adaptive
> reference; the largest observed relative difference was approximately
> \(10^{-14}\). This value describes the observed agreement and is not an
> accuracy claim beyond the \(10^{-10}\) tolerance requested from the adaptive
> calculation.
>
> For an exponential scale of 0.1 yr, Simpson integration on a fixed regular
> grid reached errors of several hundred percent with 200 intervals and about
> 50% with 1000 intervals as the starting age moved between grid nodes. Keeping
> the largest error over the tested grid positions below approximately 1%,
> 0.1%, and 0.01% required about \(5\times10^4\), \(6\times10^5\), and
> \(5\times10^6\) intervals, respectively. The CDF–partial-first-moment result
> remained consistent with the analytical and adaptive references without
> refining the tracer-response grid around the narrow distribution
> (Fig. [A1]; Appendix A3).

### Version plus prudente sans différence observée à \(10^{-14}\)

> A separate comparison examined numerical behavior for narrow
> shifted-exponential distributions. Across exponential scales from 0.02 to
> 2 yr, the CDF–partial-first-moment calculation remained within the tolerance
> of the analytical and adaptive references. For an exponential scale of
> 0.1 yr, Simpson integration on a fixed regular grid reached errors of several
> hundred percent with 200 intervals and about 50% with 1000 intervals as the
> starting age moved between grid nodes. Keeping the largest error over the
> tested grid positions below approximately 1%, 0.1%, and 0.01% required tens
> of thousands, hundreds of thousands, and several million intervals,
> respectively (Fig. [A1]; Appendix A3).

La seconde version est recommandée pour le texte principal. La valeur observée
à \(10^{-14}\) peut être conservée dans l’annexe et dans les données de
qualification.

## 6. Ajout proposé à la Discussion

### Emplacement

Dans la section consacrée aux comparaisons contrôlées, après le paragraphe
général expliquant qu’un élément du workflow peut être modifié en maintenant
les autres constants.

### Texte proposé

> Controlled comparisons also require the forward calculation to remain
> numerically regular as the parameters change. With a fixed grid, a narrow
> distribution may fall differently between the grid nodes as its starting age
> changes. The resulting numerical errors can appear as irregularities or
> artificial local minima in the objective function and can affect both
> optimization and posterior sampling. By integrating probability and first
> moment over each tracer-response interval, the CDF–partial-first-moment
> formulation avoids this dependence on grid position for the piecewise-linear
> tracer histories tested here.
>
> The multi-distribution qualification shows that width alone does not determine
> the gain. The largest fixed-grid costs occurred in two categories: a moving
> cutoff at which the density does not vanish, and an integrable density
> singularity at an endpoint. Narrow shifted-exponential, uniform, and PEM
> cases belong to the first category. A gamma distribution with shape 0.5 and
> several other endpoint-singular cases belong to the second. In contrast,
> narrow inverse-Gaussian and lognormal distributions have smooth internal
> peaks and reached the tested accuracy on much smaller fixed grids. Broad and
> smooth distributions may therefore already be evaluated accurately at
> moderate cost; neither narrowness nor a moving bound is sufficient by itself.
>
> Such configurations may represent only part of the admissible parameter
> space, but they cannot be ignored in a flexible calibration framework.
> Optimizers and MCMC samplers evaluate the forward model away from the final
> solution and may explore narrow distributions, parameter bounds, or different
> starting ages. The forward operator should therefore remain reliable over the
> declared parameter domain of every supported LPM, rather than only near the
> final calibrated parameters.

### Version courte pour limiter la longueur de la Discussion

> Controlled comparisons require the forward calculation to remain regular as
> the parameters change. Optimizers and MCMC samplers may explore narrow
> distributions and parameter bounds even when the final solution lies
> elsewhere. Numerical errors in these regions can create artificial
> irregularities or local minima in the objective function. The forward
> operator should therefore remain reliable over the declared parameter domain
> of every supported LPM, rather than only near the final calibrated
> parameters. The shifted-exponential comparison in Appendix A3 demonstrates
> this requirement for one representative difficult case.

## 7. Proposition d’Appendix A3

### Titre de l’Appendix A

> **Appendix A. Numerical implementation, verification, and discretization of
> the forward operator**

### Titre de la nouvelle section

> **A3. Numerical accuracy and cost for narrow shifted distributions**

### A3.1. Purpose and numerical design

> The general verification in Appendix A2 assesses the forward operator across
> four classical LPM families. The present comparison addresses a different
> question: how the numerical methods behave when most of the probability is
> concentrated over a short age interval and the age at which the distribution
> begins changes during calibration.
>
> We used the shifted-exponential distribution with exponential scale \(\mu\)
> and starting age \(s\). Seven scales were tested: 0.02, 0.05, 0.1, 0.25, 0.5,
> 1, and 2 yr. The starting age varied from 20 to 25 yr. Two tracer responses
> were considered. The first was linear in age and has an exact analytical
> convolution over the finite integration window. The second used the CFC-11
> input history for an observation in 2010.
>
> Three numerical calculations were compared. PyAges used its prepared
> CDF–partial-first-moment calculation. The CFC-11 reference used adaptive
> Gauss–Kronrod quadrature after the change of variable
> \(x=(\tau-s)/\mu\); all CFC-11 input-history dates were supplied explicitly
> to the quadrature as interval breaks. Relative and absolute quadrature
> tolerances were \(10^{-10}\), and the omitted exponential-tail probability
> was at most \(10^{-14}\). Composite Simpson integration used fixed regular
> age grids that were prepared once and were not adjusted when \(s\) changed.

### A3.2. Dependence on grid position

> When Simpson integration used a fixed regular grid, the result depended on
> where the starting age fell between two grid nodes. The effect was strongest
> for the narrowest distributions. In the CFC-11 calculation, the largest
> relative error across all tested scales and starting ages was approximately
> 2200% with 200 intervals and 370% with 1000 intervals. For \(\mu=0.1\) yr,
> the corresponding largest errors were approximately 380% and 55%.
>
> The errors varied repeatedly as the starting age moved across the grid,
> producing oscillations in the predicted concentration. PyAges remained
> consistent with the adaptive reference over the same parameter sweep. The
> largest observed relative difference was approximately \(10^{-14}\), below
> the requested reference tolerance. The analytical linear-response case gave
> the same qualitative result without uncertainty from adaptive quadrature.

#### Figure A1 proposée

Utiliser de préférence la figure combinant :

1. concentration CFC-11 en fonction de l’âge de départ ;
2. différence par rapport à la référence adaptative ;
3. enveloppe d’erreur pour les sept valeurs de \(\mu\).

L’artefact existant correspondant est
`figure2_cfc11_prediction_regularity.pdf`.

#### Légende proposée

> **Figure A1. Dependence of the CFC-11 convolution on the position of a narrow
> shifted-exponential distribution relative to a fixed regular grid.**
> (a) Predicted CFC-11 concentration in 2010 for \(\mu=0.1\) yr as the starting
> age varies. (b) Difference from the adaptive reference. (c) Largest relative
> error over the tested starting ages for each exponential scale. The adaptive
> and PyAges curves overlap at the plotted scale. The Simpson grids contain 200
> and 1000 intervals over the 70 yr integration window and are not adjusted as
> the starting age changes.

### A3.3. Resolution needed by a fixed regular grid

> To estimate the resolution needed by fixed-grid Simpson integration, we
> tested up to five million intervals. For each pair \((\mu,N)\), the reported
> error is the largest error over 21 starting-age locations and 257 positions
> within one grid step. The reference is the exact integral of the
> piecewise-linear CFC-11 response, so this part of the comparison does not add
> adaptive-quadrature uncertainty.
>
> The largest error decreased approximately in proportion to
> \(1/(\mu N)\) over the finest tested grids. Although Simpson integration has
> higher formal order for a smooth function sampled on a fixed domain, the
> discontinuous start of the shifted density moves between grid nodes in this
> experiment. The resulting convergence is therefore approximately first
> order.

#### Table A2 proposée

| \(\mu\) (yr) | Intervals for about 1% | Intervals for about 0.1% | Intervals for about 0.01% |
|---:|---:|---:|---:|
| 0.02 | 280,000 | 3,100,000 | 23,000,000\* |
| 0.05 | 125,000 | 940,000 | 9,400,000\* |
| 0.10 | 56,000 | 625,000 | 5,000,000 |
| 0.25 | 25,000 | 280,000 | 2,100,000 |
| 0.50 | 11,000 | 125,000 | 1,400,000 |
| 1.00 | 5,000 | 56,000 | 625,000 |
| 2.00 | 3,400 | 38,000 | 280,000 |

> \*Estimated from the observed first-order trend because the required
> resolution exceeded the maximum of five million tested intervals. Other
> entries are the first tested resolutions meeting the target and should be
> interpreted as resolution brackets rather than exact thresholds.

#### Figure A2 proposée

Utiliser `figure4_simpson_resolution_requirement.pdf`.

#### Légende proposée

> **Figure A2. Resolution required by fixed-grid Simpson integration for narrow
> shifted-exponential distributions.** Each curve gives the largest relative
> error over the tested starting-age positions and grid phases. Horizontal
> lines indicate errors of 1%, 0.1%, and 0.01%. The approximately parallel
> trends show that the required resolution increases as the exponential scale
> decreases.

### A3.4. Repeated-evaluation cost

> Timing measurements reproduced the prepared calculation used during
> calibration. Tracer histories and grids were constructed once. Each repeated
> evaluation changed the shifted-exponential parameters and recomputed the
> convolution. The reported PyAges timings include parameter validation and
> assignment. Simpson calculations reused the prepared grid, tracer response,
> and integration weights. Adaptive quadrature reused the interpolated tracer
> history but reconstructed its quadrature points and subdivisions for every
> parameter set.

#### Table A3 proposée pour \(\mu=0.1\) yr

| Target error | PyAges (ms/evaluation) | Adaptive quadrature (ms/evaluation) | Fixed-grid Simpson (ms/evaluation) | Adaptive/PyAges | Simpson/PyAges |
|---:|---:|---:|---:|---:|---:|
| about 1% | 0.33 | 0.57 | 2.1 | 1.7 | 6 |
| about 0.1% | 0.33 | 0.68 | 23 | 2.1 | 70 |
| about 0.01% | 0.33 | 0.65 | 190 | 2.0 | 570 |

> On the test machine, the prepared CDF–partial-first-moment calculation was
> therefore approximately 6 to 600 times faster than fixed-grid Simpson
> integration as the requested error decreased from 1% to 0.01%, and about
> twice as fast as adaptive quadrature. These provisional values are taken from
> the most recent timing CSV files and must be updated after the final
> synchronized run. The
> implementation- and hardware-dependent timings are indicative of the
> potential gains when a regular grid would otherwise need to be very fine;
> they are not general speedup factors.

La projection à une tolérance de \(10^{-10}\) pour Simpson doit rester
secondaire. Elle repose sur une extrapolation d’ordre 1 au-delà des cinq
millions d’intervalles effectivement testés. Elle peut être mentionnée dans les
données complémentaires, mais ne devrait pas servir de résultat principal.

### A3.5. Effect on a CFC-11 time series

> We also held the shifted-exponential parameters fixed
> (\(\mu=0.1\) yr and \(s=20.17\) yr) and varied the CFC-11 observation date
> from 1980 to 2025. The adaptive and PyAges calculations produced overlapping
> smooth curves. Fixed-grid Simpson integration produced artificial temporal
> oscillations, with largest relative errors of approximately 260% for 200
> intervals and 55% for 1000 intervals. As the observation date changed, the
> length and spacing of the fixed grid also changed, moving the narrow
> distribution through different positions relative to the grid nodes.

#### Figure A3 proposée

Utiliser `figure5_cfc11_time_curve_aliasing.pdf`.

#### Légende proposée

> **Figure A3. Effect of fixed-grid discretization on a forward CFC-11 time
> series.** A fixed shifted-exponential distribution
> (\(\mu=0.1\) yr, \(s=20.17\) yr) is applied from 1980 to 2025. The adaptive
> and PyAges calculations overlap, whereas the fixed-grid calculations show
> artificial oscillations whose amplitude decreases as the number of intervals
> increases.

### A3.6. Scope and implications

> This comparison directly tests one distribution: the shifted exponential.
> It represents a broader category of difficult numerical cases in which most
> probability is concentrated over a short age interval or the age at which
> the distribution begins changes with its parameters. A shifted
> inverse-Gaussian distribution with small dispersion, a narrow uniform or
> other bounded distribution, and a mixture containing a narrow continuous
> component may show related behavior. These cases require separate tests
> before distribution-specific accuracy or performance gains can be claimed.
>
> Difficult parameter combinations may occupy only part of the admissible
> space, but optimizers and MCMC samplers can visit them during initialization,
> proposal steps, or movement near parameter bounds. Numerical errors in these
> regions can introduce artificial irregularities or local minima even when the
> final calibrated distribution is broader. A flexible forward operator should
> therefore remain reliable over the declared parameter domain of every
> supported LPM, rather than only near the final calibrated parameters.
>
> A separate multi-distribution qualification (Appendix A4) tests 41 parameter
> sets from all 12 continuous built-in families that provide cumulative mass
> and partial first moment. It includes narrow, broad, shifted, bounded,
> endpoint-singular, and heavy-tailed cases. This broadens the demonstrated
> numerical scope but does not exhaust every point in each parameter domain.
> The timing results isolate the prepared forward operator; they do not measure
> the total runtime of an MCMC workflow, data input/output, diagnostics, or
> workflow orchestration.

### A3.7. Reproducibility

> The comparison can be reproduced with:
>
> ```text
> python -m scripts.qualification.benchmark_shifted_exponential_discretization --output <new-empty-output-directory>
> ```
>
> The archived outputs include the analytical and CFC-11 parameter sweeps,
> time-series comparison, convergence and resolution tables, timing results,
> summary, figures, configuration, and provenance manifest.

## 8. Figure éventuelle dans le texte principal

Si une figure supplémentaire est acceptable dans le texte principal, utiliser
`figure2a_cfc11_concentration_aliasing.pdf` immédiatement après le nouveau
paragraphe de la section 3. Elle donne le message le plus direct sans le détail
de convergence réservé à l’annexe.

### Légende proposée

> **Figure [X]. Numerical behavior for a narrow shifted-exponential
> distribution.** Predicted CFC-11 concentration in 2010 for an exponential
> scale of 0.1 yr as the starting age varies. The adaptive and
> CDF–partial-first-moment results overlap, whereas Simpson integration on fixed
> grids of 200 and 1000 intervals varies strongly with the position of the
> starting age relative to the grid nodes. This deliberately demanding case is
> used to examine discretization and is not presented as a typical calibrated
> field distribution.

Si la longueur ou la renumérotation des figures principales pose problème,
cette figure peut rester dans l’Appendix A3. Le paragraphe de résultats dans le
texte principal reste nécessaire.

## 9. Formulations à éviter

Éviter :

- `PyAges is universally faster` ;
- `Simpson integration fails` ;
- `the method is accurate to 10^-14` ;
- `all LPMs have been qualified over all parameter values` ;
- `the benchmark proves that PyAges outperforms TracerLPM or PyTracerLab` ;
- les projections de temps d’une campagne MCMC complète comme s’il s’agissait
  de mesures directes.

Préférer :

- `remained within the tolerance of the analytical and adaptive references` ;
- `fixed-grid Simpson integration not adjusted to the starting age` ;
- `indicative of the potential gains` ;
- `for the tested narrow shifted distributions` ;
- `over the declared parameter domain of every supported LPM` ;
- `additional distribution-specific tests are required`.

## 10. Artefacts sources

Résultats et protocole :

- `results/shifted_exponential_discretization/REPORT.md` ;
- `results/shifted_exponential_discretization/summary.json` ;
- `results/shifted_exponential_discretization/regularity_summary.csv` ;
- `results/shifted_exponential_discretization/simpson_requirements.csv` ;
- `results/shifted_exponential_discretization/same_tolerance_costs.csv` ;
- `results/shifted_exponential_discretization/cfc11_time_curve_summary.csv` ;
- `results/shifted_exponential_discretization/manifest.json`.

Figures proposées :

- texte principal éventuel :
  `figures/figure2a_cfc11_concentration_aliasing.pdf` ;
- Appendix Figure A1 :
  `figures/figure2_cfc11_prediction_regularity.pdf` ;
- Appendix Figure A2 :
  `figures/figure4_simpson_resolution_requirement.pdf` ;
- Appendix Figure A3 :
  `figures/figure5_cfc11_time_curve_aliasing.pdf`.

## 11. Extension multi-distributions proposée après l’investigation

### Placement recommandé

Conserver A3 pour l’exponentielle décalée : ce cas explique clairement le
mécanisme de phase de grille et les oscillations artificielles. Ajouter ensuite
une section **A4. Parameter regimes across continuous LPM families**. Cette
séparation évite de mélanger la démonstration mécanistique fondée sur Simpson
avec la comparaison générale fondée sur une grille régulière au point milieu.

Dans le texte principal, deux phrases dans les résultats ou la section 5.1
suffisent. La Discussion doit porter l’interprétation : le gain dépend surtout
de la régularité de la densité à ses limites et de la mobilité de ces limites,
pas seulement de la largeur de la distribution.

### Résultat quantifié à reprendre

La campagne couvre 41 jeux de paramètres appartenant aux 12 familles continues
qui fournissent une CDF et un premier moment partiel. La résolution d’une grille
fixe est déterminée dans le pire cas parmi une réponse constante, une réponse
linéaire, CFC‑11 et sept positions sous-maille lorsque la distribution peut se
déplacer.

À la cible de 0,1 % :

- 38 cas sur 41 atteignent effectivement la cible avant 500 000 cellules ;
- quatre comparaisons à précision atteinte donnent un gain supérieur à 10× :
  gamma de forme 0,5 (~186×), exponentielle décalée étroite (~82×), PEM étroit
  (~41×) et uniforme étroite (~23×) ;
- trois autres cas n’atteignent pas la cible à 500 000 cellules et fournissent
  donc seulement des bornes inférieures de gain : bêta en U (~107×), Weibull de
  forme 0,5 (~97×) et generalized gamma large (~57×) ;
- les inverse-gaussiennes et lognormales à pic interne étroit sont des
  contre-exemples importants : environ 500 cellules suffisent et la grille fixe
  préparée est moins coûteuse dans les implémentations testées.

Ces valeurs sont indicatives des gains potentiels sur la machine et avec les
implémentations consignées dans le manifeste. Les trois bornes inférieures ne
doivent pas être présentées comme des comparaisons à précision égale.

### Texte anglais proposé pour A4

> We extended the discretization analysis to 41 parameter sets from the 12
> continuous built-in LPM families that provide cumulative probability and
> partial first moment. The cases covered narrow and broad distributions,
> moving and fixed bounds, smooth internal peaks, endpoint singularities, and
> heavy tails. Fixed-grid resolution was selected from the largest relative
> error obtained for constant, linear, and CFC-11 responses and, where a
> location parameter was available, for seven positions within one grid cell.
>
> Distribution width alone did not predict computational benefit. At a 0.1%
> target, four accuracy-matched cases were more than ten times faster with the
> CDF–partial-first-moment calculation. These cases involved either a moving
> cutoff with non-zero density or an integrable endpoint singularity. Three
> additional endpoint-singular cases did not reach the target with 500,000
> fixed-grid cells; their measured time ratios are lower bounds rather than
> accuracy-matched speedups. By contrast, narrow inverse-Gaussian and lognormal
> distributions have smooth internal peaks and reached the target with about
> 500 fixed-grid cells in the tested setup.
>
> These results identify a scoped advantage rather than general superiority.
> The strongest benefit is expected when parameter changes move a non-smooth
> part of the density across the grid, or when pointwise PDF sampling converges
> slowly near an integrable endpoint singularity. The forward implementation
> must nevertheless remain reliable throughout each declared parameter domain,
> because optimization and posterior sampling can visit these regimes even when
> the final calibrated distribution is smoother.

### Figures et artefacts pour A4

Figure principale d’A4 :

- `results/lpm_integration_regimes/figures/figure3_gain_range_by_distribution.pdf`
  pour montrer directement la dépendance aux paramètres au sein de chaque
  famille.

Figure complémentaire, si la place le permet :

- `results/lpm_integration_regimes/figures/figure1_distribution_width_and_grid_requirement.pdf`
  pour montrer que la largeur seule n’explique pas la résolution requise.

Sources complètes :

- `results/lpm_integration_regimes/REPORT.md` ;
- `results/lpm_integration_regimes/case_catalog.csv` ;
- `results/lpm_integration_regimes/fixed_grid_requirements.csv` ;
- `results/lpm_integration_regimes/gain_classification.csv` ;
- `results/lpm_integration_regimes/summary.json` ;
- `results/lpm_integration_regimes/manifest.json`.

Commande de reproduction :

```text
python -m scripts.qualification.benchmark_lpm_integration_regimes --output <new-empty-output-directory>
```

## 12. Version resserrée retenue pour le manuscrit

### 12.1. Structure

Dans la section 3, le passage ne justifie pas une nouvelle sous-section
numérotée : il reste une qualification de l’opérateur direct et comprend deux
paragraphes seulement. Utiliser un intertitre court, placé juste avant le
premier benchmark inverse :

> **Numerical behavior for narrow shifted distributions.**

Si le style de la revue n’autorise pas les intertitres courants, utiliser une
sous-section non numérotée et ne pas l’ajouter à la table des matières. Le reste
de la structure est :

| Emplacement | Ajout retenu |
|---|---|
| Methods | Un paragraphe explicatif, sans nouvelle sous-section |
| Section 3 | Deux paragraphes sous l’intertitre ci-dessus |
| Discussion | Un paragraphe dans la partie sur les comparaisons contrôlées |
| Appendix A3 | Un cas mécanistique, une figure et un tableau combiné |
| Appendix A4 | La qualification multi-distributions et une figure |

Cette organisation conserve le résultat visible dans le texte principal sans
fragmenter la section 3. A3 et A4 restent distinctes parce qu’elles ne comparent
pas exactement les mêmes méthodes : A3 étudie l’aliasing de Simpson pour une
exponentielle décalée, alors qu’A4 compare la voie de production à une grille
régulière au point milieu sur 12 familles.

### 12.2. Methods — texte à insérer

> We additionally evaluated the numerical behavior of the continuous
> convolution operator for narrow shifted distributions. The comparison used
> an exact analytical result for a linear tracer response, fixed-grid Simpson
> integration, and an independent adaptive reference computed with
> `scipy.integrate.quad`. Adaptive quadrature evaluates the product of the
> tracer response and the transit-time density at selected ages, estimates the
> local integration error, and adds points where needed. Because the linearly
> interpolated CFC-11 history can change slope at each input-data date, the
> corresponding ages were supplied as mandatory interval limits; the adaptive
> calculation then refined each interval separately. Exponential scales from
> 0.02 to 2 yr and minimum transit times from 20 to 25 yr were tested. A broader
> qualification covered 41 parameter sets from the 12 continuous LPM families
> implemented with cumulative probability and partial first moment. The
> complete designs are reported in Appendices A3 and A4.

Ici, `adaptive quadrature` ne désigne donc pas une grille particulière. C’est
une intégration qui choisit elle-même où ajouter des points à partir d’une
estimation locale de l’erreur. La phrase sur les dates CFC-11 signifie que les
changements de pente connus de la courbe interpolée sont fournis à l’algorithme
au lieu de lui demander de les retrouver numériquement.

### 12.3. Section 3 — juste avant le premier benchmark inverse

> **Numerical behavior for narrow shifted distributions.** A separate
> comparison examined numerical behavior for narrow shifted-exponential
> distributions. Across exponential scales from 0.02 to 2 yr, the
> CDF–partial-first-moment calculation remained within the tolerance of the
> analytical and adaptive references. For an exponential scale of 0.1 yr,
> Simpson integration on a fixed regular grid reached errors of several
> hundred percent with 200 intervals and about 50% with 1000 intervals as the
> minimum transit time moved between grid nodes. Keeping the largest error
> over the tested grid positions below approximately 1%, 0.1%, and 0.01%
> required tens of thousands, hundreds of thousands, and several million
> intervals, respectively (Fig. A1; Appendix A3).
>
> The broader qualification showed that distribution width alone did not
> determine the computational gain. At a 0.1% error target, four
> accuracy-matched cases were approximately 23 to 186 times faster with the
> CDF–partial-first-moment calculation than with the tested fixed-grid
> implementation. Three additional cases did not reach the target with
> 500,000 grid cells, so their time ratios are only lower bounds. The largest
> fixed-grid costs occurred for a moving lower age limit with non-zero density
> or an integrable density singularity at an endpoint, whereas narrow smooth
> internal peaks could be resolved with much smaller grids (Fig. A2;
> Appendix A4). These implementation- and hardware-dependent timings are
> indicative of potential gains, not general speedup factors.

Le premier paragraphe reprend volontairement des ordres de grandeur dans le
texte principal. Les valeurs détaillées et les comptes de travail restent dans
A3 et A4.

### 12.4. Discussion — texte à insérer

> Controlled comparisons require the forward calculation to remain regular as
> the parameters change. Optimizers and MCMC samplers may explore narrow
> distributions and parameter bounds even when the final solution lies
> elsewhere. Numerical errors in these regions can create artificial
> irregularities or local minima in the objective function. The forward
> operator should therefore remain reliable over the declared parameter domain
> of every supported LPM, rather than only near the final calibrated
> parameters. The shifted-exponential comparison in Appendix A3 demonstrates
> this requirement for one representative difficult case. The broader
> comparison in Appendix A4 shows that the largest cost reductions are mainly
> associated with a moving lower age limit where the density remains non-zero,
> or with an integrable endpoint singularity; a narrow distribution with a
> smooth internal peak does not necessarily give the same gain.

### 12.5. Appendix A3 — version compacte

> **A3. Numerical behavior of narrow shifted-exponential distributions**
>
> The general verification in Appendix A2 assesses the forward operator across
> four classical LPM families. Here we address a different question: how the
> numerical calculation behaves when most of the probability is concentrated
> over a short age interval and the minimum transit time changes during
> calibration. We used shifted-exponential distributions with exponential
> scale \(\mu\) equal to 0.02, 0.05, 0.1, 0.25, 0.5, 1, or 2 yr and minimum
> transit time \(s\) between 20 and 25 yr. The two responses were a linear
> function of age, for which the convolution has an exact analytical result,
> and the CFC-11 input history for an observation in 2010.
>
> The CFC-11 reference used adaptive Gauss–Kronrod quadrature through
> `scipy.integrate.quad` after the change of variable
> \(x=(\tau-s)/\mu\). In these coordinates the shifted-exponential density is
> \(\exp(-x)\). The ages corresponding to the CFC-11 input-data dates were
> supplied as mandatory interval limits because the interpolated response can
> change slope at these points. Relative and absolute quadrature tolerances
> were \(10^{-10}\), and the omitted exponential-tail probability was at most
> \(10^{-14}\). Composite Simpson integration used fixed regular age grids
> prepared once and not moved when \(s\) changed.
>
> The fixed-grid result depended strongly on the position of \(s\) between two
> grid nodes. For \(\mu=0.1\) yr, the largest relative error over the tested
> positions was approximately 380% with 200 intervals and 55% with 1000
> intervals. The errors oscillated as \(s\) moved across the grid. The
> CDF–partial-first-moment result remained consistent with the analytical and
> adaptive references without refining the tracer-response grid around the
> narrow distribution (Fig. A1).

> **Figure A1. Numerical behavior of a narrow shifted-exponential distribution
> on fixed regular grids.** (a) Predicted CFC-11 concentration in 2010 for
> \(\mu=0.1\) yr as the minimum transit time varies. (b) Difference from the
> adaptive reference. (c) Largest relative error over the tested minimum
> transit times for each exponential scale. The adaptive and
> CDF–partial-first-moment curves overlap at the plotted scale. The Simpson
> grids contain 200 and 1000 intervals over the 70 yr integration window and
> are not adjusted as \(s\) changes.

Fichier retenu :
`results/shifted_exponential_discretization/figures/figure2_cfc11_prediction_regularity.pdf`.

> To compare repeated-evaluation costs, all tracer histories, grids, and
> method-specific coefficients were prepared before timing. For
> \(\mu=0.1\) yr, Table A2 reports both elapsed time and a method-level work
> count. The latter is not a floating-point-operation count: a vectorized call
> over an array, a scalar integrand call, and a PDF value have different costs.
> It nevertheless shows how the amount of work scales as the requested
> fixed-grid accuracy increases.

| Largest error target | CDF–PFM calculation | Adaptive reference | Fixed-grid Simpson |
|---:|---|---|---|
| about 1% | 312 edge ages, 624 cumulative values, 311 bin contributions; 0.33 ms | mean 155 scalar integrand calls, maximum 168; 0.57 ms | 56,251 PDF values; 2.1 ms |
| about 0.1% | 312 edge ages, 624 cumulative values, 311 bin contributions; 0.33 ms | mean 155 scalar integrand calls, maximum 168; 0.68 ms | 625,001 PDF values; 23 ms |
| about 0.01% | 312 edge ages, 624 cumulative values, 311 bin contributions; 0.33 ms | mean 155 scalar integrand calls, maximum 168; 0.65 ms | 5,000,001 PDF values; 186 ms |

> **Table A2. Method-level work and repeated-evaluation time for
> \(\mu=0.1\) yr.** The 624 cumulative values in the CDF–partial-first-moment
> calculation are the CDF and partial first moment evaluated together at 312
> ages. Simpson uses one more PDF value than its number of intervals. Adaptive
> counts are means over the tested minimum transit times; their maximum is also
> reported. Preparation is excluded for all three methods.
>
> On the test machine, these measurements corresponded to time ratios of about
> 6, 70, and 570 relative to the CDF–partial-first-moment calculation as the
> largest fixed-grid error decreased from 1% to 0.01%. The adaptive calculation
> took about twice as long. These timings depend on the tested implementations
> and hardware and are reported only as an indication of the potential gains
> when a conventional grid would otherwise need to be very fine. They are not
> general speedup factors. The comparison concerns integration strategies and
> does not rank PyAges against other software packages.

Cette version d’A3 remplace les anciennes sous-sections A3.1–A3.7. La courbe
temporelle CFC-11, la figure de convergence seule et les extrapolations à
\(10^{-10}\) restent dans l’archive de qualification, mais ne sont pas ajoutées
au manuscrit.

### 12.6. Appendix A4 — version compacte

> **A4. Parameter regimes across continuous LPM families**
>
> We extended the analysis to 41 parameter sets from the 12 continuous built-in
> LPM families that provide cumulative probability and partial first moment.
> The cases included narrow and broad distributions, moving and fixed limits,
> smooth internal peaks, endpoint singularities, and heavy tails. The reference
> integrated the exact probability mass and first moment over each linear
> tracer-response segment. The comparison used a regular midpoint grid for a
> constant response, a linear response, and CFC-11. When a distribution could
> move relative to the grid, seven positions within one cell were tested and
> the largest error was retained.
>
> At a 0.1% target, 38 of the 41 cases reached the requested accuracy with at
> most 500,000 cells. Four accuracy-matched cases had a fixed-grid to
> CDF–partial-first-moment time ratio above ten: a gamma distribution with
> shape 0.5 (approximately 186), a narrow shifted exponential (82), a narrow
> PEM distribution (41), and a narrow moving uniform distribution (23). Three
> additional cases did not reach the target at 500,000 cells: a U-shaped beta
> distribution, a Weibull distribution with shape 0.5, and a broad generalized
> gamma distribution. Their measured ratios, approximately 107, 97, and 57,
> are lower bounds and not accuracy-matched speedups.
>
> Distribution width alone did not predict computational benefit. The largest
> fixed-grid requirements occurred when parameter changes moved a lower age
> limit at which the density remained non-zero, or when pointwise PDF sampling
> converged slowly near an integrable endpoint singularity. By contrast, the
> narrow inverse-Gaussian and lognormal cases had smooth internal peaks,
> reached the target with 500 cells, and were less expensive with the tested
> prepared fixed-grid implementation. The benefit is therefore specific to
> distributions and parameter regimes rather than a general ranking of
> integration methods (Fig. A2).

> **Figure A2. Dependence of repeated-evaluation cost on distribution family
> and parameters at a 0.1% error target.** Each point is the time ratio between
> the tested regular midpoint-grid calculation and the prepared
> CDF–partial-first-moment calculation. Lines show the range across parameter
> sets within a family. Open triangles denote cases for which 500,000 cells did
> not reach the target, so the plotted ratios are lower bounds. Vertical lines
> mark ratios of 10 and 100.

Fichier retenu :
`results/lpm_integration_regimes/figures/figure3_gain_range_by_distribution.pdf`.

> These cases do not exhaust every point in each parameter domain. The forward
> implementation must nevertheless remain reliable throughout the declared
> domain because an optimizer or MCMC sampler may visit difficult regimes even
> when the final calibrated distribution lies elsewhere. The timings isolate
> the prepared forward calculation and do not include input/output,
> diagnostics, or complete calibration-workflow costs.

La seconde figure sur la largeur des distributions reste dans les artefacts de
qualification. Elle n’est pas nécessaire dans l’article : le message essentiel
est déjà visible dans l’étendue des rapports de temps au sein de chaque famille
sur la Figure A2.
