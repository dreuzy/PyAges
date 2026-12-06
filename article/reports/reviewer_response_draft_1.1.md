# Response to reviewers — PyAges 1.1

Date: 2 December 2026

<!-- Internal working note, not for submission:
RC2-M4 remains open. Manuscript base: tracked revision r050
(`PyAges_GMD_revision_1.1_tracked_r050.docx`; SHA-256
`BB56582D8EA1FADDCE42F0DAAD8221D3874464AA2C1178EBCF519A257F942EBB`).
PyAges 1.1 is the publication release described in the revised manuscript.
Final page and line references will be added after the manuscript has
stabilized. Reviewer comments are reproduced verbatim in blue.
-->

## General revision status

The revised manuscript is accompanied by a frozen reproducibility release.
This release contains the stabilized code, locked computational environment,
versioned inputs, fixed random seeds, execution manifests, and the complete
rerun of all simulations supporting the manuscript. The tagged release and
the archived outputs provide the code, inputs, results, and audit trail used
for the revision.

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

We revised the Introduction, Sect. 2.2, the Discussion, and Appendix E to state
more clearly what PyAges contributes. Its CDF–partial-first-moment formulation
provides a common treatment for continuous LPMs with contrasting shapes, while
discrete masses are handled directly. Independent calculations qualify the
forward operator across four classical LPM families. The same interface also
supports shifted, mixed, and shape-free distributions and can accommodate
additional LPMs without changing the convolution or inference layers.

PyAges keeps tracer definitions, LPMs, convolution, and calibration separate.
Users can add tracer data or LPM implementations, change an inference
assumption, and run controlled sensitivity analyses without rebuilding the
rest of the workflow. Deterministic calibration and posterior sampling use the
same forward calculation, and the settings needed to reproduce each analysis
are retained. The revised Discussion makes explicit that this flexibility is
scientifically useful because the alternatives retain a common tested
numerical core rather than relying on separate implementations.

The software follows the same design principle. General numerical operations
are delegated to established libraries, principally NumPy and SciPy, while
PyAges code focuses on tracer and LPM interfaces, convolution, validation, and
run records. This reduces bespoke numerical code and keeps the package within
the standard scientific Python stack. Automated tests, independent forward
calculations, and end-to-end benchmarks provide the corresponding evidence.
Figure 1 and Sect. 2.2 present this design, while Appendix E places it in
relation to PyTracerLab and TracerLPM.

### Manuscript changes and evidence

- Introduction: states the intended role and contribution of PyAges and adds
  broad groundwater-tracer and residence-time syntheses (Turnadge and Smerdon,
  2014; de Dreuzy and Ginn, 2016).
- Sect. 2.2 and Figure 1: show the component interfaces and the route from
  tracer and LPM definitions to convolution, calibration, and posterior output.
- Sect. 5.1: explains how the numerical formulation and software design support
  controlled changes to tracer, LPM, calibration, and optimization choices.
- Appendix E and Table E1: added a version-specific comparison with PyTracerLab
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
  failure records are retained in a separate versioned comparison archive.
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

We isolated the effect of the objective function by re-optimizing all 480
PyAges EPM and DM cases with relative L1 and relative L2. Observations, bounds,
starting points, the Powell optimizer, and all numerical settings were held
fixed; TracerLPM was not rerun.

Relative L2 gave a smaller mean-age error in 288 cases, compared with 187 for
L1 and five ties. Median errors were 1.8 and 2.1 yr, respectively
(Holm-adjusted paired Wilcoxon p = 2.7 × 10⁻⁶). This advantage was modest and
did not extend to the second parameter, for which the two objectives performed
similarly (p = 0.181). Using relative L1 also reduced the median
between-software mean-age difference from 0.51 to 0.32 yr, but did not
improve recovery of the generating parameters or remove the larger case-level
discrepancies.

The objective function therefore explains part, but not all, of the difference
between PyAges and TracerLPM. Neither objective is uniformly better: relative
L2 performs slightly better for mean age on average, whereas second-parameter
recovery and individual cases show no consistent winner. Boundary solutions
and six local-minimization exceptions were retained and are reported with the
complete paired results in Appendix B and the machine-readable reproducibility
material.

### Manuscript changes and evidence

- Methods: added the controlled relative-L1/relative-L2 design, common Powell
  optimizer, paired tests, and Holm adjustment.
- Results: added the mean-age and second-parameter recovery results and the
  qualified historical join with TracerLPM.
- Appendix B: added Table B1, Figure B1, boundary counts, and the six retained
  local-minimization exceptions.
- The public reproducibility documentation maps the L1/L2 comparison to the
  `s3_1_tracerlpm` case and its archived outputs.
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

We characterized the joint posterior structure of the shifted-exponential benchmark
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
levels and individual chains, together with the joint posterior structure. No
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
and t0 marginal posterior densities estimated by kernel smoothing, and the
better-constrained MTT posterior, and added a concise posterior-shape
assessment and a 19-case correlation summary to Appendix C.
The full diagnostic settings and outputs are supplied in the reproducibility
archive.

### Manuscript changes and evidence

- Sect. 3.2: corrected the sampling-chain description, quantified Pearson and
  Spearman correlations, and qualified the mode assessment as exploratory.
- Figure 2: replaced by a three-panel joint/marginal/MTT representation for
  case 9.
- Appendix C: added a concise smoothing- and chain-sensitivity statement,
  Table C1, and the cross-case conclusion; detailed diagnostic settings remain
  in the reproducibility archive.
- The public reproducibility documentation maps the joint-posterior
  post-processing to the `s3_2_shifted_exponential` case and its archived
  outputs.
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

We revised the opening of the field-application section and Sect. 5.3 so that
the field examples complement, rather than repeat, the controlled
cross-software benchmark.

The USGS dataset proposed in Reviewer 2, Major Comment 4 provides a more direct
field setting because it contains observations, model structures, and
published TracerLPM interpretations. We have audited the release and completed
a staged deterministic study on the strictly compatible cases. The results
are discussed under RC2-M4. They remain comparisons between conditional
interpretations, not independent validation of groundwater age, and have not
been added to the manuscript pending scientific validation of the case
selection and preprocessing assumptions.

### Manuscript changes and evidence

- Sect. 4: clarified that Holten is an external comparison with a published
  multi-tracer interpretation, whereas Ploemeur is a controlled contrast of
  temporal information within one inference workflow.
- Sect. 4.1: quantified the Holten comparison over all 28 published age
  fractions and stated the limitation of the external reference.
- Sect. 4.2: retained the same shifted-exponential workflow for both Ploemeur
  windows and stated the distinct conclusions at F09 and F11 without repeating
  them in successive paragraphs.
- Sect. 5.3: distinguishes forward verification, cross-software inversion,
  external field reproduction, and sensitivity to temporal information and
  error assumptions.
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

The proportional uncertainty assumption required both qualification and a
sensitivity test. PyAges is designed for this type of controlled comparison:
we changed only the relative-error scale, using sigma_i = r |Cobs,i| with r =
0.10, 0.20, and 0.30 for the four Ploemeur calibrations. Observations, model,
bounds, priors, forward calculation, initialization, seeds, and MCMC settings
were held fixed. This isolates the effect of the error assumption from changes
in the model or numerical procedure.

The revised manuscript describes 20% as a pragmatic intermediate scale that
may combine sampling, conditioning, analytical, and model-representation
uncertainties. It is not treated as a universal instrumental precision or an
optimal value. No absolute error floor was applied; the audited observations
contain no zero concentration.

All 12 posterior ensembles met the convergence criteria (maximum split-R-hat =
1.00453; minimum bulk and tail ESS = 1,526 and 1,483). Across the tested
10–30% range, the ordering of the full-record and 2014–2015 calibrations was
unchanged at both wells. At F09, the full-record t50 medians were 1.55, 4.18,
and 6.48 yr, compared with 15.12, 13.29, and 13.59 yr for 2014–2015. At F11,
the full-record median remained near 85 yr, while the 2014–2015 median
decreased from 59.37 to 55.80 yr.

The qualitative comparison therefore remained identifiable at the largest
tested uncertainty, 30%. This is the upper bound of the experiment, not a
universal failure threshold. At that scale, the absolute F09 estimate was less
stable, while the F11 mismatch and parameter-bound influence persisted. The
analysis demonstrates why the configurable PyAges workflow is useful: one
assumption can be varied without changing the rest of the inference problem.
Numerical convergence does not by itself establish model adequacy or parameter
identifiability.

### Manuscript changes and evidence

- Sect. 4.2: explains why 20% is used as the intermediate benchmark scale and
  states the main sensitivity result: the full-record/window ordering persists
  through 30%, while the absolute F09 estimate is less stable and the F11
  mismatch persists.
- Sect. 5.2: uses the sensitivity experiment to distinguish convergence, fit,
  parameter identifiability, stability of t50, structural error, and temporal
  interpretation.
- Appendix D2: gives sigma_i = r |Cobs,i|, the 10/20/30% design, Figure D1 with
  posterior medians and 80% and 95% credible intervals, and a concise field-result
  interpretation consistent with Sect. 4.2.
- The public reproducibility documentation maps the 10/20/30% analysis to the
  `s4_2_ploemeur` case and its archived outputs.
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
are closed in tracked revision r050. For Minor Comment 7, the authors retained
the current Figure 1 together with the more detailed explanation in Sect. 2.2
rather than expanding the figure into a software-architecture diagram.

### Minor comment 1 — meaning of “within 0.02”

<div style="color: #0000FF;">

L23: The expression “within 0.02” is ambiguous. Please clarify what this value
represents and whether it is dimensionless.

</div>

The Abstract now states that the comparison concerns 28 dimensionless age
fractions and reports the maximum absolute difference directly as 1.8
percentage points. Section 4.1 also gives the equivalent dimensionless value,
0.018.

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
reference of Vehtari et al. (2021). The methods now explain in plain terms that
split-R-hat checks whether chain segments agree on the same posterior, whereas
ESS expresses the information in correlated draws as an approximate number of
independent samples. Because the archived campaigns used documented variants
of these diagnostics, each value is interpreted against the threshold defined
for that campaign rather than compared directly across campaigns.

### Minor comment 7 — module interactions

<div style="color: #0000FF;">

Section 2.2: Although Figure 1 provides an overview of the toolkit, a more
detailed diagram illustrating the functions and interactions of the individual
modules would improve clarity.

</div>

Figure 1 now shows the route from tracer and LPM components through convolution
and modeled values to calibration and posterior output. Its examples use
distribution categories (shifted, discrete, and mixed) and consistent tracer
notation (SF₆ and ³H), and all boxes use the same light-grey visual treatment. Sect. 2.2
explains the shared interfaces, validated configuration, and extension routes
for external tracer definitions and LPM implementations. Together, the figure
and text make the functions and interactions of the scientific modules
explicit without turning the overview into a detailed software-architecture
diagram.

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

Appendix E now compares the documented scope of PyAges 1.1, PyTracerLab 0.2.9,
and TracerLPM 1.1.0. Table E1 covers their tracer and
LPM support, numerical methods, calibration, extension, reproducibility, and
verification or demonstration evidence. We did not run a direct
PyAges–PyTracerLab performance test.

PyTracerLab provides a graphical interface and a wider choice of samplers. Its
demonstrations are reported in the cited SSRN preprint, which had not been peer
reviewed when we prepared the revision. Statements about release 0.2.9 are
therefore based on the versioned package and documentation. The table lists
DREAM as an available method, but does not take its presence as evidence of
greater sampling efficiency.

Our separate DREAMzs–MH comparison, described in the response to Reviewer 1,
Major Comment 2, found no DREAMzs advantage for the low-dimensional PyAges
cases tested. This was not a test of the DREAM implementation in PyTracerLab.

TracerLPM is an established USGS release with a documented Excel/Solver
workflow. Its approach to extension and reproducible batch analyses differs
from that of PyAges, but the comparison does not rank the scientific validity
or future maintenance of the tools.

The PyAges entries in Table E1 are supported by the evidence assembled for this
study. Its forward calculation was checked independently in 270 cases and then
used in the 480 paired inversions, the sensitivity analyses, and the field
examples. The source, configurations, tests, and numerical outputs are
versioned and archived. PyAges also delegates general numerical operations to
NumPy and SciPy, leaving its own code to handle tracer and LPM interfaces,
convolution, validation, and run records.

### Manuscript changes and evidence

- The PyTracerLab preprint supports its architecture and examples, but it was
  not peer reviewed and is not used alone for release-specific claims.
- Appendix E and Table E1 separate feature availability from scientific
  qualification and report the 19 LPM definitions available in PyAges 1.1.
- The availability of DREAM is reported as a feature, not as evidence of
  higher efficiency. The separate DREAMzs comparison is discussed under
  Reviewer 1, Major Comment 2, and is not attributed to PyTracerLab.
- The Introduction and Sect. 5.1 connect the design choices to the numerical
  qualification and archived analyses reported in the manuscript.
- Sect. 4.1 states the tracer assumptions used at Holten. The working-source
  boundary is unchanged: normalized `81Kr` and `36Cl_ideal` remain Unreleased
  and are not listed in Table E1 as capabilities of PyAges 1.1.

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

We agree that verification alone does not demonstrate practical added value.
We therefore added a targeted comparison of discretization methods for narrow
shifted-exponential distributions. The 270-case campaign continues to verify
the forward calculation across four classical LPM families, including
concentrations close to zero; the new comparison addresses numerical
regularity and repeated-evaluation cost.

With a fixed grid, the computed concentration can depend strongly on where the
minimum transit time falls between grid nodes. For an exponential scale of
0.1 yr, keeping the largest error over the tested grid positions below
approximately 1%, 0.1%, and 0.01% required about 56,000, 625,000, and
5,000,000 Simpson intervals, respectively. The prepared
CDF–partial-first-moment calculation used the same 312 tracer-grid edge ages at
all three accuracy levels. On the test machine it was approximately 6, 70, and
570 times faster than the corresponding fixed-grid calculations and about
twice as fast as the independent adaptive reference. These
implementation- and hardware-dependent timings are indicative of potential
gains when a conventional grid would otherwise need to be very fine; they are
not general speedup factors.

We also extended the analysis to 41 parameter sets from all 12 continuous LPM
families implemented with cumulative probability and partial first moment. At
a 0.1% target, four accuracy-matched cases had a time ratio above ten. The
largest fixed-grid requirements were associated with a moving lower age limit
where density remained non-zero or with an integrable endpoint singularity.
Narrow inverse-Gaussian and lognormal cases with smooth internal peaks were
important counterexamples: they reached the target with 500 cells and were
less expensive with the tested prepared fixed grid. The result is therefore a
scoped benefit for particular distributions and parameter regimes, not a
general ranking of integration methods or software packages.

The paired inversions, the L1/L2 analysis, and the Bayesian benchmark then test
parameter recovery, sensitivity, and posterior identifiability. Holten and
Ploemeur test reproduction of a published field interpretation and the use of
repeated observations. Together, these analyses distinguish verification of
the forward equations, a demonstrated numerical benefit in specified regimes,
and the workflow-level value of applying controlled changes through a common
forward operator.

### Manuscript changes and evidence

- The numerical-assessment section now distinguishes verification of the
  selected equations from evaluation of the complete workflow.
- The 270-case independent campaign and its two-regime treatment of
  significant and near-zero concentrations are documented in Sect. 3 and
  Appendix A.
- Sect. 3 now distinguishes independent forward verification from the
  targeted numerical-regularity and repeated-evaluation analyses before the
  first inverse benchmark. Appendix A3 gives the shifted-exponential design,
  relative timings, an illustrative MCMC cost projection, and limitations.
- Appendix A4 reports the 41-case qualification across the 12 continuous LPM
  families and identifies the distribution and parameter regimes in which a
  fine conventional grid is costly.
- Sect. 5.1 explains how the common forward operator supports controlled
  changes in the objective function and observational-error assumptions;
  it also explains why the operator must remain regular when optimization or
  MCMC explores difficult parts of the declared parameter domain. Sect. 5.2
  distinguishes fit, convergence, and identifiability.
- Appendix E explains why a common qualified calculation is useful across
  contrasting model structures without asserting a general speed advantage.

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
treated as evidence that the model is adequate. Holten is the main
hydrogeological demonstration. Ploemeur complements it by showing how the
inferred age changes when the observation period is extended. We have not
performed a quantitative sensitivity analysis of pumping, recharge regime,
aquifer geometry, or future hydroclimatic conditions.

### Manuscript changes and evidence

- Sect. 2.1: clarified how independent hydrogeological knowledge can enter
  through physically justified bounds or informative priors.
- Sect. 4.1 and Appendix D1: made the Holten age-bin, vadose-delay, tracer,
  old-water-end-member, and prior-sensitivity assumptions explicit.
- Sect. 4.2 and Sects. 5.2–5.3: separated the controlled observation-period
  contrast from a complete hydrogeological reinterpretation of Ploemeur and
  retained the unsuccessful F11 fit as scientific evidence.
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

### Provisional response — USGS audit and staged deterministic study

We retrieved and audited the USGS release proposed by the reviewer. It contains
1,282 records for 1,279 distinct SampleIDs. The reported TracerLPM ages and
model outputs are conditional interpretations, not independent measurements of
groundwater age. Tracer corrections, parameter bounds, preprocessing, and the
historical objective must therefore be considered before comparing results.

A staged deterministic study was completed on the cases whose direct
calculation could be reconstructed without changing PyAges production code.
It comprised 76 direct calculations at the published parameters, 62 local
optimizations, and 34 broader multi-start controls. Direct agreement was common
but not universal: 64 of 76 cases were within 0.25 observation-error RMS of the
published predictions, whereas seven exceeded one observation-error RMS. The
local optimizations converged in 59 of 62 cases, but ten showed large parameter
displacements and eleven approached a bound. Of the 32 robust controls that
completed within the time limit, twelve showed substantial disagreement among
optimizers. Difficult and unsuccessful cases were retained.

Across all 34 selected robust cases, including the two controls that reached
the time limit, the search had already found a lower value of the reconstructed
PyAges objective than at the published parameter point; in 27 cases it was at
least ten times lower. This does not show that the historical TracerLPM Solver
missed its own optimum: the exact historical objective, bounds, tolerances, and
some preprocessing conventions are not fully archived, and the two forward
calculations are not numerically identical for every tracer. The defensible
conclusion is that a lower valley was found for the reconstructed PyAges
problem.

Four extended diagnostic MCMC cases confirmed that numerical convergence and
global exploration are separate questions. Two met the prespecified numerical
criteria, although one converged only within one of the detected valleys; two
remained non-converged after 20,000 transitions per chain. These cases are not
a representative sample of US aquifers and do not support a national
validation or a uniform MCMC campaign. The current result is therefore an
audit extension, not a completed field-validation campaign. A broader analysis
requires author validation of the hydrogeological strata, tracer corrections,
bounds, and unsupported model conventions.

### Manuscript changes and evidence

- No USGS result or broader-campaign conclusion has been inserted in the
  manuscript while the scientific scope and preprocessing assumptions remain
  under author review.
- The manuscript presents Holten and Ploemeur as complementary benchmarks and
  demonstrations rather than comprehensive validation across field settings.
- The isolated study records source files, compatibility decisions, case
  selection, configurations, deterministic results, diagnostic chains, and
  unsuccessful cases without modifying the canonical article campaign.
- No production code, canonical campaign output, release, or tag was changed
  for this comment.

<!-- Internal decision required before submission:
RC2-M4 remains open pending author validation of the hydrogeological
stratification, preprocessing assumptions, and the scope of any result to be
reported. Do not present the current deterministic set as representative, do
not describe the published interpretations as ground truth, and do not infer a
national applicability range or general sampler performance.
If the completed campaign and scientific review support manuscript inclusion,
the intended location is a concise Sect. 4.3, with interpretation in Sect. 5.3
and technical detail in a new Appendix G. Appendix F should receive at most a
short evidence update rather than the campaign results themselves.
-->

## Reviewer 2 — Minor comments

The three corrections below are already present in tracked revision r050. The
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
