# Response to reviewers — PyAges 1.0.2

Date: 30 November 2026

<!-- Internal working note, not for submission:
RC2-M4 remains open. Manuscript base: tracked revision r031
(PyAges_GMD_revision_1.0.2_tracked_r031.docx; SHA-256
5ED1F4174357033C12375E97F3C379110D24DD0ACCD22D2CBB7A6866B7ED39E3).
Final page and line references will be added after the manuscript has
stabilized. Reviewer comments are reproduced verbatim in blue.
-->

## Reviewer 1 — Major comment 1: contribution relative to existing tools

### Reviewer comment

<div style="color: #0000FF;">

The Introduction should more clearly identify the limitations of existing
tools and the specific challenges addressed by PyAges. In particular, what are
the theoretical or computational advantages of PyAges over existing packages
such as TracerLPM? The authors should better distinguish the contributions of
the proposed toolkit from those of previous implementations.

</div>

### Response

We clarified the scope of PyAges in the Introduction, Sect. 2.2, the
Discussion, and Appendix G. The revised text makes two points more directly.
First, the CDF–partial-first-moment formulation provides a common treatment of
continuous LPMs with contrasting shapes, while discrete masses are handled
directly. Second, deterministic calibration and posterior sampling call the
same forward calculation, and the run configuration records the model and
numerical settings.

Figure 1 and Sect. 2.2 show how users supply tracer data or LPM implementations
and retain the same calculation path and diagnostics. Appendix G compares the
documented scope of PyAges 1.0.2 with PyTracerLab and TracerLPM. We do not
present PyAges as a new LPM theory, a new Bayesian sampler, or a generally
superior replacement for existing software.

### Manuscript changes and evidence

- Introduction: clarified the intended role and contribution of PyAges.
- Sect. 2.2 and Figure 1: clarified the component interfaces and the route from
  tracer and LPM definitions to convolution, calibration, and posterior output.
- Sect. 5.3: connected configurability and extension to controlled scientific
  comparisons and reproducibility.
- Appendix G and Table G1: added a version-specific comparison with PyTracerLab
  and TracerLPM without assigning an overall ranking.
- The 270-case forward qualification, 480 paired cross-software inversions,
  L1/L2 sensitivity analysis, and case-level provenance provide the supporting
  evidence; the comparison does not infer performance from a feature list.

## Reviewer 1 — Major comment 2: Metropolis–Hastings efficiency

### Reviewer comment

<div style="color: #0000FF;">

The toolkit employs the conventional Metropolis-Hastings (M-H) algorithm,
which may suffer from low sampling efficiency. Have the authors considered
more advanced algorithms, such as DRAM or DREAM, to improve computational
efficiency and posterior exploration? Relevant references include DOI:
10.1029/2019WR025474 and https://github.com/jaspervrugt/DREAM-Suite.

</div>

### Response

We examined the reviewer's suggestion in a controlled comparison before
deciding whether to add another sampler to PyAges. The comparison was run
entirely outside the package: BayesianTools 0.1.9 DREAMzs and the existing
Metropolis–Hastings (MH) sampler evaluated the same versioned PyAges posterior
target, with the same observations, bounds, dispersed starting states, and
target-evaluation budgets. We used four chains for a one-parameter control and
a correlated two-parameter case, with three independent runs of 2,500
transitions per chain. The correlated case was also run for 10,000 transitions
per chain. DREAMzs used the package-default settings (`nCR = 3`, `DEpairs = 2`,
10% snooker proposals, and an archive update every ten generations). Both
samplers were assessed using the same criteria: rank-normalized split-R-hat <
1.01 and bulk and tail ESS > 300.

For the one-parameter control, MH met all criteria in three runs out of three,
compared with two out of three for DREAMzs. For the correlated case at the
short budget, MH qualified in one run out of three and DREAMzs in none; the
median DREAMzs/MH ratio of bulk ESS per target evaluation was 0.306. At 10,000
transitions per chain, both samplers converged to concordant posteriors: the
largest difference between posterior means was 0.038 pooled posterior standard
deviations. DREAMzs nevertheless retained only 52.4% of the MH bulk-ESS
efficiency and took 86.5 s, compared with 57.4 s for MH. A separate sensitivity
run with adaptive crossover was less favourable than the package-default
DREAMzs configuration. Because these wall times include the external R–Python
bridge, ESS per target evaluation is the primary efficiency comparison.

DREAMzs therefore did not improve convergence, effective-sample efficiency, or
wall time for the tested low-dimensional PyAges targets. We retained
MH and did not add a DREAM implementation or runtime dependency. This is a
scoped decision, not a general claim that DREAM(ZS) is inferior: its advantages
may become relevant for substantially higher-dimensional or genuinely
multimodal problems. The external comparison bridge and complete run records
have been archived so that the decision can be revisited if such a PyAges use
case arises. Compatibility problems observed with PyDREAM under NumPy 2.x and
the additional R–BayesianTools–reticulate stack required by the working
comparator reinforced, but did not determine, this decision.

The revised manuscript describes the retained MH workflow more precisely: a
pilot-estimated fixed correlated Gaussian proposal, multiple independent
chains, and prespecified split-R-hat and effective-sample-size checks. All
posterior results reported in the manuscript met their campaign-specific
diagnostic thresholds.

### Manuscript changes and evidence

- Bayesian methods: specified the pilot-estimated fixed correlated proposal,
  multiple-chain design, and diagnostic interpretation.
- Introduction: defined DiffeRential Evolution Adaptive Metropolis (DREAM) at
  first occurrence in the discussion of PyTracerLab.
- Sect. 3.2 and the field applications: retained the campaign-specific
  split-R-hat and ESS evidence.
- The external matched comparison used the unchanged PyAges posterior target
  and common diagnostics; its starts, seeds, manifests, hashes, raw chains, and
  failure records are retained in the reproducibility archive.
- No DREAM code or dependency was added to PyAges, and no result from the
  canonical 1.0.2 article campaign was replaced.

<!-- Internal status:
RC1-M2 is closed. The matched external comparison is archived at
C:\pyages-runs\reviewer-rc1-m2-dream-comparison-20261130T105000+0100.
Do not generalize the result beyond the tested low-dimensional targets or
describe DREAM as a PyAges 1.0.2 feature.
-->

## Reviewer 1 — Major comment 3: parameter recovery and objective functions

### Reviewer comment

<div style="color: #0000FF;">

Table 3 indicates that PyAges and TracerLPM exhibit different advantages under
different experimental conditions. The authors should further explain the
reasons for these differences, particularly why one toolkit achieves better
parameter recovery in certain cases but performs worse in others. The
influence of the optimization methods and objective functions should also be
discussed.

</div>

### Response

We separated the effect of the objective function from the other differences
between the PyAges and TracerLPM workflows by performing a controlled paired
sensitivity analysis over all 480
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
- The complete paired results and the six retained exceptions are included in
  the reproducibility material.

## Reviewer 1 — Major comment 4: equifinality and posterior distributions

### Reviewer comment

<div style="color: #0000FF;">

The manuscript repeatedly discusses non-uniqueness, commonly referred to as
equifinality in hydrology. However, the posterior characteristics associated
with this phenomenon are not sufficiently explored. Equifinality may manifest
as strong parameter correlations, broad posterior regions, or multimodal
distributions. I suggest presenting additional figures demonstrating marginal
and bivariate posterior distributions to better illustrate parameter
equifinality and potential multimodality.

See DOI: 10.1002/2017WR020906.

</div>

### Response

We characterized the posterior geometry of the shifted-exponential benchmark
by post-processing the retained samples from the canonical PyAges 1.0.2
campaign; no MCMC chain was rerun. For each of the 18
ordinary configurations, the analysis uses the five final 10,000-iteration
chains and 39,995 retained samples. Case 10 uses only the five final chains
extended to 20,000 iterations, yielding 79,995 retained samples; the
superseded 10,000-iteration chains are not counted twice. We calculated
MTT = μ + t0 for each paired posterior draw and retained the canonical
split-R-hat and ESS diagnostics.

The new analysis shows a strong negative dependence between μ and t0. Across
the 19 configurations, the median Pearson correlation is −0.951 and the
median Spearman correlation is −0.949. The median posterior standard
deviations relative to the generating values are 32.1% for μ, 26.6% for
t0, and 8.6% for MTT; the corresponding median relative half-widths of the
central 10–90% intervals are 40.8%, 34.2%, and 11.0%. Thus, μ and t0 can
compensate along an equifinal ridge, while MTT calculated from each paired draw
is much better constrained. For case 9 in revised Figure 2 (μ = 10 yr,
t0 = 30 yr, MTT = 40 yr), Pearson r = −0.9711 and the MTT posterior median is
40.27 yr, with a central 10–90% interval of 37.90–43.74 yr.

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
- The complete post-processing settings and outputs are included in the
  reproducibility material.

## Reviewer 1 — Major comment 5: TracerLPM comparisons at the field sites

### Reviewer comment

<div style="color: #0000FF;">

Sections 4.1 and 4.2. I suggest including results from established tools, such
as TracerLPM, in the Holten and Ploemeur applications. Such comparisons would
provide stronger evidence of the practical advantages and reliability of
PyAges.

</div>

### Response

The software comparison and the two field applications address different
questions. We therefore did not add new TracerLPM inversions for Holten or
Ploemeur simply to repeat the synthetic comparison.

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

## Reviewer 1 — Major comment 6: proportional uncertainty at Ploemeur

### Reviewer comment

<div style="color: #0000FF;">

Figure 4. The authors assume a constant relative observation uncertainty of
20%. However, this assumption produces substantially larger absolute
uncertainties for higher observed concentrations, as illustrated in Figure 4e.
The authors should further justify this error model and discuss whether it
adequately represents actual measurement and sampling uncertainties.

</div>

### Response

The proportional uncertainty assumption required explicit qualification and a
sensitivity analysis. We assessed the four Ploemeur
shifted-exponential calibrations with sigma_i = r |Cobs,i| and r = 0.10, 0.20,
and 0.30. The observations, model, parameter bounds, uniform priors, forward
operator, initialization, random seeds, and MCMC settings were otherwise held
fixed. The canonical 20% chains were reused byte-for-byte, and the 10 and
30% cases were calculated separately. Derived t50 values and predictions were
computed from complete posterior rows.

The revised manuscript describes 20% as a pragmatic intermediate scale that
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
30%, respectively. At 10%, 44.1% of mu draws and 50.8% of t0 draws were
within 1% of their lower allowed ranges. The corresponding medians for the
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
  10/20/30% design, stated that no floor was used, and qualified the 20%
  intermediate scenario.
- Sect. 4.2 results: reported the quantity-specific F09 and F11 sensitivity,
  the persistent F09 ordering, the F11 mismatch, and the distinction between
  convergence, fit, and identifiability.
- Sect. 5.2: interpreted the sensitivity experiment as a test of a likelihood
  assumption and retained cautious statements about mu, t0, t50, structural
  error, and temporal interpretation.
- Appendix F: added Figure F1, Table F1 with 80% and 95% credible intervals,
  Table F2 with convergence, correlation, and boundary diagnostics, and the
  tracer-level fit interpretation.
- The complete ensemble summaries, boundary diagnostics, and tracer-level
  results are included in the reproducibility material.
- No chain was rerun and no archived result was modified during manuscript
  integration.

## Reviewer 1 — Major comment 7: use of posterior medians

### Reviewer comment

<div style="color: #0000FF;">

The authors primarily report posterior medians rather than means. Please
explain the rationale for this choice and whether it is related to the
skewness or other characteristics of the posterior distributions.

</div>

### Response

We use the posterior median as the primary scalar summary because it is the 0.5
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

## Reviewer 1 — Minor comments

The official requests are reproduced verbatim in blue. All 13 minor comments
are closed in tracked revision r031. For Minor Comment 7, the authors retained
the current Figure 1 together with the more detailed explanation in Sect. 2.2
rather than expanding the figure into a software-architecture diagram.

### Minor comment 1 — meaning of “within 0.02”

<div style="color: #0000FF;">

L23: The expression “within 0.02” is ambiguous. Please clarify what this value
represents and whether it is dimensionless.

</div>

The Abstract now states that the comparison concerns 28 dimensionless age
fractions, that 0.02 is equivalent to two percentage points, and that the
maximum absolute difference is 0.018.

### Minor comment 2 — official name of mesas.py

<div style="color: #0000FF;">

L59: “mesas.py” appears to be a Python filename rather than a formal software
name. Please use the official name of the algorithm or software package.

</div>

The Introduction now identifies mesas.py as a Python package, consistently
with the software name and the cited publication, rather than presenting it as
an unexplained filename.

### Minor comment 3 — definitions of abbreviations

<div style="color: #0000FF;">

L62, L109-110, and L175: Please define TTD, CFCs, SF₆, pptv, and YAML at their
first occurrence.

</div>

Transit-time distribution (TTD), chlorofluorocarbons (CFCs), sulfur
hexafluoride (SF₆), parts per trillion by volume (pptv), and YAML (YAML Ain't
Markup Language) are now defined at first occurrence in the manuscript body.

### Minor comment 4 — definition of DREAM

<div style="color: #0000FF;">

L65: Please avoid using DREAM without defining the acronym. Alternatively, use
the more general term MCMC where appropriate.

</div>

DREAM is now expanded at first occurrence as DiffeRential Evolution Adaptive
Metropolis. Where the text refers to the broader class rather than that
specific algorithm, MCMC is used.

### Minor comment 5 — name of the residual metric

<div style="color: #0000FF;">

L137: Would RMSE, or more precisely a normalized RMSE, be a more appropriate
designation for the reported metric?

</div>

The metric is now defined as the dimensionless root-mean-square of standardized
residuals,

`RMS_norm(theta) = sqrt(J(theta) / m)`.

The text states explicitly that this is not an RMSE in concentration units and
not a reduced chi-square statistic.

### Minor comment 6 — original Gelman–Rubin reference

<div style="color: #0000FF;">

L153: Please consider citing the original Gelman-Rubin convergence-diagnostic
literature in addition to the more recent references.

</div>

Gelman and Rubin (1992) has been added alongside the modern split-R-hat
reference of Vehtari et al. (2021).

### Minor comment 7 — module interactions

<div style="color: #0000FF;">

Section 2.2: Although Figure 1 provides an overview of the toolkit, a more
detailed diagram illustrating the functions and interactions of the individual
modules would improve clarity.

</div>

Figure 1 now shows the route from tracer and LPM components through convolution
and modeled values to calibration and posterior output. Sect. 2.2 explains the
shared interfaces, validated configuration, and extension routes for external
tracer definitions and LPM implementations. Together, the figure and text make
the functions and interactions of the scientific modules explicit without
turning the overview into a detailed software-architecture diagram. The
description remains within the current 1.0.2 source boundary.

### Minor comment 8 — position of the integration formulation

<div style="color: #0000FF;">

Section 2.2.4: The CDF-partial-first-moment integration scheme is part of the
theoretical and numerical formulation. I suggest moving its description closer
to Equation (1).

</div>

The CDF–partial-first-moment formulation is now introduced immediately after
the convolution equation and before the software-implementation details. The
full interval equations and adaptive discretization details remain in the
dedicated numerical subsection and Appendix A.

### Minor comment 9 — deterministic optimization algorithms

<div style="color: #0000FF;">

L258-259: Please specify which deterministic optimization algorithms are
implemented in PyAges.

</div>

The calibration section now names the bounded SciPy implementations of Powell
(default), Nelder–Mead, and L-BFGS-B.

### Minor comment 10 — percentage formatting

<div style="color: #0000FF;">

L321: Please change “8 %” to “8%” for consistency with the suggested
percentage formatting.

</div>

All percentages in the manuscript now use the same style, without a space
before the percent sign. The “8%” occurrence, tables, captions, and appendices
were checked together.

### Minor comment 11 — square-root formatting

<div style="color: #0000FF;">

L352: The mathematical formatting of the square-root expression should be
improved.

</div>

The square-root expression is now set as a mathematical radical in the
definition of `RMS_norm`. Figure 2 also labels the normalized data-misfit
surface as `sqrt(J/4)` and defines the quantity in its caption.

### Minor comment 12 — field-case wording

<div style="color: #0000FF;">

L360: Consider using “the Holten case” and “the Ploemeur case” for clearer
references to the field applications.

</div>

The opening of the field section now uses “The Holten case” and “The Ploemeur
case” and states their distinct roles.

### Minor comment 13 — two-year unsaturated-zone delay

<div style="color: #0000FF;">

L377-378: The description of the unsaturated-zone transit time is unclear.
Please clarify the physical meaning of the assumed two-year delay and
explicitly define the variable “a”.

</div>

The Holten methods now define `a` as saturated-zone age and state that the
tritium input for a sample collected at time `t` is evaluated at `t - a - 2`
years. The additional two years represent prescribed unsaturated-zone transit
before saturated recharge, during which tritium decays and tritiogenic ³He is
produced. The remaining transport and retention assumptions are stated
explicitly.

## Reviewer 2 — Major comment 1: structured comparison with related tools

### Reviewer comment

<div style="color: #0000FF;">

The manuscript compares PyAges with TracerLPM but does not provide a systematic
comparison with other closely related tools, particularly PyTracerLab, which
also offers Python-based workflows and Bayesian inference. It is therefore
difficult to distinguish capabilities already available elsewhere from those
introduced or substantially improved by PyAges.

Please provide a structured comparison covering supported tracers and model
families, numerical methods, calibration and uncertainty analysis,
extensibility, and reproducibility. Direct tests of the most relevant
differences would help establish the role of PyAges within the existing
software landscape.

</div>

### Response

As described in our response to Reviewer 1, Major Comment 1, we clarified the
role of PyAges in the manuscript. Appendix G now provides a version-specific
comparison with PyTracerLab and TracerLPM. Table G1 reports the documented
model families, numerical methods, calibration options, extension mechanisms,
reproducibility records, and published verification evidence. It is a
comparison of scope, not a performance ranking.

The current PyAges 1.0.2 source contains 19 registered LPM definitions,
whereas the frozen article campaign used 12. The independent forward
qualification covers four classical families. Tracer and LPM extensions use
the same convolution and calibration interfaces, and each run retains its
configuration and provider information. No direct PyAges–PyTracerLab
performance test was performed, and Table G1 does not imply one.

### Manuscript changes and evidence

- A source-based comparison identifies the software versions, common
  capabilities, interface choices, and claims that remain unestablished.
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
- The 1.0.2 boundary is retained: the coupled Holten 3H/3He calculation belongs
  to the frozen campaign, whereas normalized `81Kr` and `36Cl_ideal`
  definitions remain Unreleased and are not listed as 1.0.2 capabilities.

## Reviewer 2 — Major comment 2: numerical verification and demonstrated added value

### Reviewer comment

<div style="color: #0000FF;">

The comparisons with independent reference calculations and TracerLPM support
the correctness of the implementation. They do not, by themselves, establish
an improvement over existing tools. As the authors acknowledge, parameter
recovery under added noise is broadly comparable between PyAges and
TracerLPM.

The manuscript should distinguish more clearly between verification of the
implementation and evidence of added value.

For example, under what conditions does the CDF–partial-first-moment
integration scheme offer a practical advantage in accuracy, robustness, or
computational cost? Which analyses become substantially easier or newly
feasible because of the modular architecture? A new implementation need not
outperform existing software in every respect, but its main benefits should be
demonstrated rather than inferred from a list of features.

</div>

### Response

The 270-case campaign verifies the forward calculation across four classical
LPM families and several grid refinements, including cases with concentrations
close to zero. It does not test computational speed. The
CDF–partial-first-moment formulation computes continuous interval
contributions from probability mass and first moment, while discrete masses
are evaluated directly. This provides one calculation path for LPMs with
contrasting shapes instead of requiring a separate numerical treatment for
each case.

The practical evidence is narrower than a general performance claim. The
L1/L2 and observational-uncertainty analyses retain the same forward
calculation while changing one modeling choice. Differences between those
analyses can therefore be attributed more directly to that choice. We revised
the manuscript to distinguish this demonstrated use from untested claims about
computational cost or general software superiority.

### Manuscript changes and evidence

- The numerical-assessment section now distinguishes verification of the
  selected equations from evaluation of the complete workflow.
- The 270-case independent campaign and its two-regime treatment of
  significant and near-zero concentrations are documented in Sect. 3 and
  Appendix A.
- Sect. 5.3 relates the common forward operator to the controlled L1/L2
  comparison, the observational-uncertainty sensitivity analysis, posterior
  diagnostics, and the synthetic and field applications.
- Appendix G explains why a common qualified calculation is useful across
  contrasting model structures without asserting a general speed advantage.
- No additional numerical campaign was required for this clarification.

## Reviewer 2 — Major comment 3: hydrogeologically defensible interpretation

### Reviewer comment

<div style="color: #0000FF;">

A central difficulty for users is obtaining a defensible interpretation from
limited tracer observations. A close fit alone does not establish that the
inferred transit-time distribution adequately represents the groundwater
system or will remain useful under different conditions.

Section 5 discusses prior information, parameter non-uniqueness, and
structural uncertainty, but the field examples do not fully demonstrate how
users can incorporate hydrogeological understanding into their analysis.
Please show, through at least one field example, how knowledge of recharge,
aquifer structure, flow conditions, and abstraction informs the choice of
model structure and parameter constraints.

It would also be useful to examine how these choices affect conclusions and
their sensitivity to the observation period and hydroclimatic conditions.

The request is not for the software to identify a uniquely correct
interpretation automatically. Rather, the manuscript should demonstrate how
the framework helps users move from fitting observations to developing a more
robust interpretation, without relying on increasingly flexible mathematical
fits.

</div>

### Response

We now state explicitly how hydrogeological information enters the two field
analyses. At Holten, the long well screens motivate an age-mixture
representation. The four age classes, the two-year vadose-zone delay, the
tracer corrections, and the old-water end member are taken from the published
interpretation before calibration; they are not selected because they improve
the fit. The alternative Dirichlet prior then tests one remaining assumption
while retaining this structure.

At Ploemeur, the shifted-exponential model is held fixed while the observation
period is changed. The longer record reduces the age ambiguity at F09 but
reveals persistent tracer discrepancies at F11. Chain convergence is not
treated as evidence that the model is adequate. Holten is therefore the main
demonstration of hydrogeological conditioning, and Ploemeur provides a
complementary test of robustness to the observation period. We have not
performed a quantitative sensitivity analysis of pumping, recharge regime,
aquifer geometry, or future hydroclimatic conditions.

### Manuscript changes and evidence

- Sect. 2.1: clarified how independent hydrogeological knowledge can enter
  through physically justified bounds or informative priors.
- Sect. 4.1 and Appendix D: made the Holten age-bin, vadose-delay, tracer,
  old-water-end-member, and prior-sensitivity assumptions explicit.
- Sect. 4.2 and Sect. 5: separated the controlled observation-period contrast
  from a complete hydrogeological reinterpretation of Ploemeur and retained the
  unsuccessful F11 fit as scientific evidence.
- The revision does not add a more flexible mathematical fit to force
  agreement and does not claim that PyAges identifies a uniquely correct TTD.

## Reviewer 2 — Major comment 4: broader field evaluation

### Reviewer comment

<div style="color: #0000FF;">

The two field sites demonstrate the workflow, but they provide limited
coverage of hydrogeological settings, groundwater age structures, tracer
combinations, and data availability. A broader evaluation would help establish
the software’s applicability and identify conditions under which inference
becomes difficult or unreliable.

Suitable public datasets are available. For example, Jurgens et al. (2022),
Over a third of groundwater in USA public-supply aquifers is Anthropocene-age
and susceptible to surface contamination, is associated with a USGS data
release covering 1,279 sites in 21 Principal Aquifers. The release includes
environmental tracer data, TracerLPM results, and well information
https://www.sciencebase.gov/catalog/item/62857962d34e3bef0c9a6db8.

Please consider using a representative subset of this dataset, or a comparable
public dataset, spanning different hydrogeological, hydroclimatic, and data
conditions. The evaluation could address agreement with existing
interpretations, convergence, parameter identifiability, sensitivity to
assumptions, computational cost, and unsuccessful cases. The selection
criteria, necessary preprocessing, and compatibility with the supported tracer
formulations should be documented.

Existing inferred ages should be treated as benchmark interpretations rather
than independent age measurements.

</div>

### Provisional response — USGS source audit in progress

A broader evaluation could strengthen the assessment of the software's
applicability and reveal difficult or unsuccessful cases. The published
TracerLPM interpretations in the proposed USGS release are conditional
benchmark interpretations, not independent measurements of groundwater age.

The USGS source and compatibility audit is now in progress. The present
revision does not yet report a USGS reanalysis and does not imply that the two
field applications span the range of hydrogeological and data conditions in
the proposed release. The staged feasibility protocol first audits the source
tables, units, tracer corrections, uncertainty information, model structures,
licensing, and lineage; it then classifies compatibility with the tracer, LPM,
unit, likelihood, and provenance contracts of PyAges 1.0.2. No representative
site subset or pilot result will be reported until that documentary audit has
established that the scientific semantics are sufficiently documented. A
limited forward or deterministic smoke test, short MCMC diagnostic, or broader
campaign each requires the corresponding decision gate specified in the
protocol.

This procedure is intended to prevent apparent agreement caused by treating a
derived age as truth, silently changing preprocessing assumptions, or
selecting only compatible successes. The feasibility study must include at
least one difficult or failed candidate and must report convergence,
model–data agreement, identifiability, and computational cost separately.

### Manuscript changes and evidence

- No USGS result or broader-campaign conclusion has been inserted while the
  source and compatibility audit is in progress.
- The manuscript presents Holten and Ploemeur as complementary benchmarks and
  demonstrations rather than comprehensive validation across field settings.
- A staged audit and pilot specification records the source, compatibility,
  selection, and decision gates.
- No production code, canonical campaign output, MCMC chain, release, or tag
  was changed for this comment.

<!-- Internal decision required before submission:
RC2-M4 remains open pending the source-audit report. The authors must validate
any representative subset and preprocessing assumption before authorizing a
pilot or later campaign. Do not promise agreement with the USGS
interpretations, an applicability range, a cost result, or a campaign outcome.
-->

## Reviewer 2 — Minor comments

The three corrections below are already present in tracked revision r031. The
official comments are reproduced verbatim in blue.

### Minor comment 1 — missing `t0` symbols in Table 4

<div style="color: #0000FF;">

Page 18, Table 4 caption, lines 333–335: Several occurrences of t_{0} are
missing, leaving “across μ, , and MTT,” “MTT = μ+,” and “summaries of μ and”.
Please restore the missing symbols and check mathematical notation throughout
the manuscript.

</div>

The missing `t0` symbols have been restored in the caption of Table 4. The
caption now refers consistently to `mu`, `t0`, and `MTT = mu + t0`, and the
surrounding notation has been checked.

### Minor comment 2 — Appendix cross-reference

<div style="color: #0000FF;">

Page 41, line 765: “Fig. C1” should be “Fig. D1.”

</div>

The incorrect reference to Fig. C1 has been corrected to Fig. D1, and the
corresponding appendix cross-reference has been checked.

### Minor comment 3 — tritiogenic ³He terminology

<div style="color: #0000FF;">

Page 20, line 376: Please replace “Tritogenic ³He” with “tritiogenic ³He,”
consistent with the terminology elsewhere.

</div>

“Tritogenic ³He” has been replaced with “tritiogenic ³He,” and the term is used
consistently throughout the manuscript.
