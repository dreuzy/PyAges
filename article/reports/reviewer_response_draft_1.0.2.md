# Response to reviewers — working draft for PyAges 1.0.2

Date: 30 November 2026

Status: working response-letter source. Reviewer comments must be copied
verbatim from the editorial file before submission. This draft records only
responses whose supporting analyses and manuscript edits have been completed.

Manuscript base: tracked revision r027
(`PyAges_GMD_revision_1.0.2_tracked_r027.docx`; SHA-256
`5D314D69D0F74AB62CBD0ECD04EEA5FDC53F6C7195660E5DC0C6267482F16C7B`).
Final page and line references will be added only after the manuscript has
stabilized.

## Reviewer 1 — Major comment 3: parameter recovery and objective functions

### Reviewer comment

The working decision register summarizes this comment as a request to explain
the differences in parameter recovery across the 480 synthetic cases and to
clarify the roles of the objective function and optimization. Replace this
summary with the reviewer's verbatim wording in the submission version.

### Response

We thank the reviewer for asking us to separate the effects of the objective
function from the other differences between the PyAges and TracerLPM
workflows. We performed a controlled paired sensitivity analysis over all 480
synthetic EPM and DM cases. Each PyAges case was re-optimized with either the
sum of absolute relative residuals (relative L1) or the sum of squared relative
residuals (relative L2), while retaining the same observations, parameter
bounds, starting points, Powell optimizer, and numerical settings. Both
branches completed all 480 cases. TracerLPM was not rerun.

Relative L2 produced a smaller absolute mean-age error in 288 cases, compared
with 187 for L1 and five ties. The corresponding median errors were 1.79 and
2.13 yr (Holm-adjusted paired Wilcoxon p = 2.7 x 10^-6). The advantage was
therefore statistically consistent but modest in magnitude. Recovery of the
second parameter did not differ clearly between the objectives: 223 cases
favoured L2, 215 favoured L1, and 42 were ties (p = 0.181).

Using the same relative-L1 criterion as TracerLPM reduced the median absolute
between-software mean-age difference from 0.514 to 0.322 yr. It did not,
however, improve recovery of the generating parameters or remove the larger
case-level discrepancies. The objective function therefore explains part of
the typical difference between the tools, but not all of it. Because the
historical TracerLPM calculation and the current PyAges analysis remain
different complete workflows, these results do not support a general ranking
of either the loss functions or the software.

Boundary solutions were retained in the comparison: 113 for L1, 125 for L2,
and 135 cases on a bound in either branch. A cross-objective check identified
six local-minimization exceptions, five in the L1 branch and one in the L2
branch. They were retained without post-hoc restarts and are reported in the
supplementary material.

We revised the benchmark methods and results, and added a supplementary table
and paired-error figure. The full 480-case paired dataset and the six numerical
exceptions are retained as machine-readable supporting data.

### Manuscript changes and evidence

- Methods: added the controlled relative-L1/relative-L2 design, common Powell
  optimizer, paired tests, and Holm adjustment.
- Results: added the mean-age and second-parameter recovery results and the
  qualified historical join with TracerLPM.
- Appendix B: added Table B3, Figure B1, boundary counts, and the six retained
  local-minimization exceptions.
- Reproducible evidence:
  `C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428`.

### Author validation still required

Before submission, replace the summarized reviewer comment with its verbatim
wording and confirm the final numbering of Table B3 and Figure B1. The response
must continue to distinguish a controlled L1/L2 comparison within PyAges from
the historical comparison of the complete PyAges and TracerLPM workflows.

## Reviewer 1 — Major comment 4: equifinality and posterior distributions

### Reviewer comment

> The manuscript repeatedly discusses non-uniqueness, commonly referred to as
> equifinality in hydrology. However, the posterior characteristics associated
> with this phenomenon are not sufficiently explored.

The remainder of the official comment requests marginal and bivariate
posterior figures to illustrate parameter equifinality and possible
multimodality, and cites DOI `10.1002/2017WR020906`. Its complete wording is in
[Reviewer 1, major comment 4](https://doi.org/10.5194/egusphere-2026-5201-RC1)
and must be inserted verbatim in the submission letter after author
validation.

### Response

We thank the reviewer for asking us to characterize the posterior geometry of
the shifted-exponential benchmark more explicitly. We performed a
reproducible post-processing analysis of the retained samples from the
canonical PyAges 1.0.2 campaign; no MCMC chain was rerun. For each of the 18
ordinary configurations, the analysis uses the five final 10,000-iteration
chains and 39,995 retained samples. Case 10 uses only the five final chains
extended to 20,000 iterations, yielding 79,995 retained samples; the
superseded 10,000-iteration chains are not counted twice. We calculated
MTT = μ + t0 for each paired posterior draw and retained the canonical
split-R-hat and ESS diagnostics.

The new analysis shows a strong negative dependence between μ and t0. Across
the 19 configurations, the median Pearson correlation is −0.951 and the
median Spearman correlation is −0.949. The median posterior standard
deviations relative to the generating values are 32.1 % for μ, 26.6 % for
t0, and 8.6 % for MTT; the corresponding median relative half-widths of the
central 10–90 % intervals are 40.8 %, 34.2 %, and 11.0 %. Thus, μ and t0 can
compensate along an equifinal ridge, while MTT calculated from each paired draw
is much better constrained. For case 9 in revised Figure 2 (μ = 10 yr,
t0 = 30 yr, MTT = 40 yr), Pearson r = −0.9711 and the MTT posterior median is
40.27 yr, with a central 10–90 % interval of 37.90–43.74 yr.

We also examined whether apparent secondary peaks persisted across smoothing
levels and individual chains, together with the joint posterior geometry. No
stable separated marginal modes or joint posterior groups were identified in
the 19 cases. Three μ marginals (cases 2, 5, and 8) show shoulders that are
sensitive to smoothing. We describe this as an exploratory check, rather than
a formal demonstration of unimodality.

We verified the reference suggested by the reviewer (Zhang et al., 2018,
https://doi.org/10.1002/2017WR020906), which concerns multimodal parameter
distributions in nonlinear hydrologic inverse problems. We added it to
Appendix C as methodological context, without using it to infer multimodality
in this benchmark.

We revised Sect. 3.2 to quantify these correlations and uncertainty ratios,
replaced Figure 2 with a three-panel figure showing the joint ridge, the μ
and t0 marginals, and the better-constrained MTT posterior, and added a concise
posterior-shape assessment and a 19-case correlation summary to Appendix C.
The full diagnostic settings and outputs are supplied in the reproducibility
archive.

### Manuscript changes and evidence

- Sect. 3.2: corrected the sampling-chain description, quantified Pearson and
  Spearman correlations, and qualified the mode assessment as exploratory.
- Figure 2: replaced by a three-panel joint/marginal/MTT representation for
  case 9.
- Appendix C: added a concise smoothing- and chain-sensitivity statement,
  Table C3, and the cross-case conclusion; detailed diagnostic settings remain
  in the reproducibility archive.
- Reference list: added Zhang et al. (2018).
- Reproducible evidence:
  `C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624`.
- Final page and line references: to be inserted after manuscript
  stabilization.

### Author validation still required

The author approved the general interpretation on 29 November 2026: the
posterior forms a continuous negatively correlated μ–t0 region, and MTT is
better constrained than μ and t0 considered separately. The author also
approved a proportionate presentation of the posterior-shape check: the
manuscript reports the smoothing- and chain-sensitivity conclusion, while the
detailed KDE settings remain in the reproducibility archive. The statement is
not presented as a proof of unimodality.

Before submission, the complete official wording of the reviewer comment must
still be inserted verbatim and checked against RC1.

## Reviewer 1 — Major comment 5: TracerLPM comparisons at the field sites

### Reviewer comment

The working decision register summarizes this comment as a request to add
TracerLPM results for the Holten and Ploemeur field applications. Replace this
summary with the reviewer's verbatim wording in the submission version.

### Response

We thank the reviewer for this suggestion. We agree that the roles of the
software comparison and the two field applications needed to be distinguished
more clearly. We did not add new TracerLPM inversions for Holten or Ploemeur,
because the three exercises address complementary questions rather than
replicating the same comparison.

The synthetic benchmark in Sect. 3.1 provides the direct PyAges–TracerLPM
cross-check. It uses common synthetic observations and reports residuals and
parameter-recovery criteria explicitly, while retaining the qualification that
the two historical workflows use different native objectives and optimization
implementations.

Holten instead provides an external field benchmark against the four-bin age
fractions published by Visser et al. (2013). Across seven wells and four age
classes, the comparison comprises 28 fractions. The mean and median absolute
differences between the PyAges posterior medians and the published values are
0.0055 and 0.0038, respectively; the RMSE is 0.0070 and the maximum absolute
difference is 0.018. All 28 differences are below 0.02. We now state explicitly
that these published fractions are an external interpretation, not an
independent measurement of the true age distribution.

The Ploemeur application addresses a different question: it holds the
shifted-exponential inference workflow fixed and contrasts a restricted
2014–2015 sampling window with the full monitoring record. At F09, the longer
record resolves an age ambiguity; at F11, it exposes persistent
tracer-to-tracer discrepancies and therefore a limitation of the adopted
stationary interpretation. Adding a second software implementation would not
strengthen this temporal-information experiment without a separate controlled
design. This decision does not imply that TracerLPM is unable to analyse these
sites.

We revised the opening of the field-application section and the Discussion to
make these complementary purposes explicit and to avoid presenting the field
examples as additional software competitions.

### Manuscript changes and evidence

- Sect. 4: clarified that Holten is an external comparison with a published
  multi-tracer interpretation, whereas Ploemeur is a controlled contrast of
  temporal information within one inference workflow.
- Sect. 4.1: quantified the Holten comparison over all 28 published age
  fractions and stated the limitation of the external reference.
- Sect. 4.2: retained the same shifted-exponential workflow for the restricted
  and full-record Ploemeur analyses and emphasized the distinct conclusions at
  F09 and F11.
- Discussion: clarified that the field applications complement rather than
  repeat the synthetic cross-software benchmark.
- No new TracerLPM inversion was performed for either field site.
- Final page and line references: to be inserted after manuscript
  stabilization.

### Author validation still required

Before submission, replace the summarized reviewer comment with its verbatim
wording. Retain the distinction between agreement with a published external
interpretation at Holten and validation against an independently known true
age distribution, which is not available for the field site.

## Reviewer 1 — Major comment 6: proportional uncertainty at Ploemeur

### Reviewer comment

The working decision register summarizes this comment as a request to justify
the use of observational uncertainty proportional to concentration in the
Ploemeur application. Replace this summary with the reviewer's verbatim wording
in the submission version.

### Response

We agree that the proportional uncertainty assumption required explicit
qualification and a sensitivity analysis. We assessed the four Ploemeur
shifted-exponential calibrations with sigma_i = r |Cobs,i| and r = 0.10, 0.20,
and 0.30. The observations, model, parameter bounds, uniform priors, forward
operator, initialization, random seeds, and MCMC settings were otherwise held
fixed. The canonical 20 % chains were reused byte-for-byte, and the 10 and
30 % cases were calculated separately. Derived t50 values and predictions were
computed from complete posterior rows.

The revised manuscript describes 20 % as a pragmatic intermediate scale that
may combine sampling, conditioning, analytical, and model-representation
uncertainties. It is not presented as a universal instrumental precision, an
optimal value, or an independently validated estimate of structural error.
No absolute error floor was applied. The audited observations contain no zero
concentration, and the minimum positive value is 2.36769 pptv.

All 12 posterior ensembles met the prespecified convergence and sampling
criteria. Across mu, t0, and row-wise t50, the maximum rank-normalized
split-R-hat was 1.00453, the minimum bulk ESS was 1,526, and the minimum tail
ESS was 1,483. We distinguish these numerical diagnostics from model-data fit
and scientific identifiability.

The F09 full-record t50 medians were 1.55, 4.18, and 6.48 yr at 10, 20, and
30 %, respectively. At 10 %, 44.1 % of mu draws and 50.8 % of t0 draws were
within 1 % of their lower allowed ranges. The corresponding medians for the
independently calibrated 2014-2015 window were 15.12, 13.29, and 13.59 yr.
The full-record calibration therefore remained younger at all three scales,
but its absolute age and credible interval depended on the assumed error
scale. In the 2014-2015 calibration, compensating changes in mu and t0 made t50
more stable than its component parameters. This persistent contrast is
descriptive and does not demonstrate a time-varying TTD or a causal mechanism.

The F11 full-record t50 medians were 85.59, 85.38, and 85.06 yr. This apparent
stability did not validate the model: frequent contact of mu with its upper
bound and the systematic tracer mismatch persisted. The posterior-median
normalized RMSE values for CFC-11, CFC-12, and CFC-113 decreased as r
increased, but that decrease is partly mechanical because sigma_i is in the
denominator. For the 2014-2015 window, the t50 median decreased from 59.37 to
55.80 yr and the strong negative mu-t0 correlation showed compensation
between the two parameters. These results reinforce the distinction between
the stability of a derived quantity, separate parameter identifiability,
chain convergence, and an adequate tracer fit.

### Manuscript changes and evidence

- Sect. 4.2 methods: defined sigma_i = r |Cobs,i|, described the controlled
  10/20/30 % design, stated that no floor was used, and qualified the 20 %
  intermediate scenario.
- Sect. 4.2 results: reported the quantity-specific F09 and F11 sensitivity,
  the persistent F09 ordering, the F11 mismatch, and the distinction between
  convergence, fit, and identifiability.
- Sect. 5.2: interpreted the sensitivity experiment as a test of a likelihood
  assumption and retained cautious statements about mu, t0, t50, structural
  error, and temporal interpretation.
- Appendix F: added Figure F1, Table F1 with 80 % and 95 % credible intervals,
  Table F2 with convergence, correlation, and boundary diagnostics, and the
  tracer-level fit interpretation.
- Reproducible evidence:
  `C:\pyages-runs\reviewer-rc1-m6-uncertainty-1.0.2-20261129-193411`.
- No chain was rerun and no archived result was modified during manuscript
  integration.

### Author validation still required

Before submission, replace the summarized reviewer comment with its complete
verbatim wording, confirm the final destination or persistent identifier for
the RC1-M6 reproducibility material, and add final page and line references
after the manuscript has stabilized. The scientific interpretation and the
placement in Appendix F were approved for this tracked revision.

## Reviewer 1 — Major comment 7: use of posterior medians

### Reviewer comment

Reviewer 1 asks why posterior medians, rather than posterior means, are used
as the main summaries and whether this choice reflects skewness or other
features of the posterior distributions. The complete public comment is
available at <https://doi.org/10.5194/egusphere-2026-5201-RC1>. Its exact
wording must be pasted from the authors' copy before submission.

### Response

We thank the reviewer for asking us to clarify this reporting choice. We use
the posterior median as the primary scalar summary because it is the 0.5
quantile, pairs directly with the reported central quantile intervals, and is
less influenced than the mean by skewed or boundary-truncated tails. This is a
reporting convention, not a claim that the posterior mean is generally
inferior or that every posterior in the study is skewed.

We also clarified that marginal medians must not be combined as though they
formed a joint optimum. Derived quantities are calculated for every retained
posterior row before their summaries are computed. Thus, for example, the MTT
quantiles in the shifted-exponential benchmark are obtained from the paired
draws MTT(s) = μ(s) + t0(s), not by adding the marginal quantiles or medians of
μ and t0. Posterior predictions are handled analogously from complete draws.
The archived joint samples and the distributional figures remain available so
that the scalar median does not replace the uncertainty or dependence
structure.

### Manuscript changes and evidence

- Bayesian methods: added the rationale and limitations of the median as the
  primary scalar point summary.
- Sect. 3.2 and Appendix C: stated that MTT is calculated row by row before
  posterior medians and intervals are obtained.
- Figure 2 and the field figures retain distributional or interval information
  rather than reporting a median alone.
- No additional numerical calculation was required for this clarification.
- Final page and line references: to be inserted after manuscript
  stabilization.

### Author validation still required

Before submission, replace the summarized reviewer comment with its verbatim
wording. Retain the distinction between a vector of marginal medians, a median
of a derived quantity, and a prediction calculated from complete posterior
draws.

## Reviewer 2 — Major comment 1: structured comparison with related tools

### Reviewer comment

Reviewer 2 asks for a systematic, versioned comparison of PyAges with closely
related tools, particularly PyTracerLab and TracerLPM. The requested dimensions
include supported tracers and LPM families, numerical methods, calibration and
uncertainty analysis, extensibility, and reproducibility. The reviewer also
asks for direct tests of the most relevant differences where they are needed
to establish PyAges' role. The complete public comment is available at
<https://doi.org/10.5194/egusphere-2026-5201-RC2>. Its exact wording must be
pasted from the authors' copy before submission.

### Response

We have added a version-specific comparison of PyAges, PyTracerLab, and
TracerLPM in Appendix G and summarized its implications in the Introduction
and Discussion. Table G1 covers tracer representation, LPM families, forward
calculation, calibration and uncertainty analysis, interfaces, extensibility,
reproducibility, and the verification evidence available for each tool. The
comparison describes the intended workflow of each software package rather
than assigning a general rank.

The revised manuscript now states the PyAges contribution more directly.
PyAges evaluates classical, shifted, mixed, discrete, and shape-free LPMs
through a common CDF–partial-first-moment framework. The same forward operator
is used for deterministic calibration and Metropolis–Hastings sampling. API
and command-line workflows, together with validated YAML configurations,
allow users to vary tracer or LPM components and individual assumptions while
retaining the parameter definitions, numerical controls, provider provenance,
and run manifest.

We have also made the qualification of this workflow more visible. The forward
operator was compared with independent reference calculations in 270 cases
across four classical LPM families and under grid refinement. The inverse
workflow was evaluated in 480 paired cases against TracerLPM and through a
controlled L1/L2 analysis. The Bayesian and field applications additionally
use prespecified multi-chain diagnostics and archived case-level outputs.
These results test the PyAges calculation from the forward operator through
calibration and posterior reporting; they are not used to claim general
superiority over other software.

PyTracerLab provides complementary capabilities, including a graphical
interface and a broader solver selection, while TracerLPM provides an
established interactive workbook with tracer data and classical LPMs. We
therefore describe the role of PyAges as a numerically qualified and traceable
framework for controlled tracer-inference experiments. We do not claim a new
direct PyAges–PyTracerLab performance comparison.

### Manuscript changes and evidence

- A source-based comparison identifies the software versions, common
  capabilities, interface choices, and claims that remain unestablished. It
  underpins Table G1, while the fuller audit trail is retained in the reviewer
  evidence reserve.
- The attached PyTracerLab preprint has been checked against that comparison.
  It confirms the Python/GUI architecture, the four documented solvers, the
  scenario treatment of mixing fractions, and the forward, inverse, and
  multi-tracer examples. Because the preprint is not peer reviewed and does
  not identify a package release number, exact 0.2.9 claims remain tied to the
  versioned package and documentation.
- The detailed, version-specific comparison is now included in Appendix G and
  Table G1. Appendix G is used because Appendix F already contains the
  Ploemeur observational-uncertainty sensitivity analysis.
- The Introduction now identifies TracerLPM and PyTracerLab explicitly and
  presents the PyAges contribution through its numerical formulation,
  qualification, configurability, and traceable reuse.
- Sect. 5.3 now relates the user-facing workflow to the 270-case forward
  qualification, the 480 paired PyAges–TracerLPM inversions, the controlled
  L1/L2 analysis, and the Bayesian and field applications.
- The numerical-verification and cross-software sections distinguish
  implementation checks, parameter recovery, posterior analysis, and field
  interpretation.
- Sect. 4.1 now states explicitly the decay, conservation, stable-daughter,
  retention, and gas-exchange assumptions of the Holten 3H/3He calculation;
  this clarification does not change any campaign result.
- The tracer evidence note records the 1.0.2 boundary: the coupled Holten
  3H/3He calculation belongs to the frozen campaign, whereas normalized
  `81Kr` and `36Cl_ideal` definitions remain Unreleased and cannot be entered
  in a 1.0.2 capability row.

### Author validation still required

- verify the final table against the exact archived software artifacts before
  submission and retain "not established" where the sources are insufficient;
- insert final page and line references after manuscript stabilization;
- paste the reviewer's complete wording from the authors' copy.
