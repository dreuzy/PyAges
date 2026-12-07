# Response to reviewers — PyAges 1.1

Date: 7 December 2026

<!-- Internal working note, not for submission:
RC2-M4 is addressed in the current manuscript; final author approval remains
required for the submission-facing hierarchy between the 642/705 common-budget
tempered endpoint and the 663/705 consolidated endpoint after selected
extensions. The posterior analysis remains restricted to the 705 standard-
replay cases and does not pool the 195 cases requiring historical-compatibility
settings. Current manuscript bases are tracked revision
r081 (`PyAges_GMD_revision_1.1_tracked_r081_section31_consolidated.docx`;
SHA-256 `0E56B4B565DF6BBE3412D8F90406D2D3FEB610C6F1C3C2BE215DFC76ECB774E4`)
and clean revision r081
(`PyAges_GMD_revision_1.1_clean_r081_section31_consolidated.docx`;
SHA-256 `A8CABB78AF836EB2F6B78D9712D76DDF65DDE38BA0CB5D1FCA9454ADE8B4251E`).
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

The revision now also includes a large-scale comparison with published
USGS–TracerLPM interpretations. The study treats those interpretations as
conditional reference calculations rather than independent age measurements,
reproduces all 900 eligible forward calculations, and separates forward
agreement from deterministic parameter recovery and posterior identifiability.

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

We revised the Introduction, Sect. 2.2, the Discussion, and Appendix E to
clarify PyAges' contribution. Its CDF–partial-first-moment formulation provides
a common forward calculation for continuous LPMs with contrasting shapes,
while discrete masses are handled directly. The same interface supports
shifted, mixed, and shape-free distributions without changing the convolution
or inference layers, and independent calculations qualify the operator across
four classical LPM families.

PyAges also separates tracer definitions, LPMs, convolution, and calibration,
so that model or inference assumptions can be changed within a common tested
workflow. General numerical operations are delegated to NumPy and SciPy;
PyAges code focuses on the scientific interfaces, convolution, validation, and
run records. Figure 1 and Sect. 2.2 present this design, and Appendix E compares
its documented scope with PyTracerLab and TracerLPM without assigning an
overall ranking.

### Manuscript changes and evidence

- Introduction, Sect. 2.2, and Figure 1: clarify the contribution, component
  interfaces, and route from model definitions to inference.
- The Discussion relates the formulation and modular design to controlled
  changes in scientific assumptions.
- Appendix E and Table E1: compare the documented scope of the three tools.
- The supporting evidence comprises 270 forward cases, 480 paired inversions,
  the L1/L2 sensitivity analysis, and case-level provenance.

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

We tested the reviewer's suggestion in an external matched comparison.
BayesianTools 0.1.9 DREAMzs and the existing Metropolis–Hastings (MH) sampler
evaluated the same PyAges posterior target, observations, bounds, dispersed
starts, and target-evaluation budgets. Three independent four-chain runs were
performed for a one-parameter control and a correlated two-parameter case at
2,500 transitions per chain; the latter was also tested at 10,000 transitions.
Both samplers were assessed with split-R-hat < 1.01 and bulk and tail ESS > 300.

At the short budget, MH qualified in 3/3 one-parameter runs and 1/3 correlated
runs, compared with 2/3 and 0/3 for DREAMzs. In the correlated case, the median
DREAMzs/MH bulk-ESS ratio per target evaluation was 0.306. At 10,000
transitions, both samplers gave concordant posteriors, but DREAMzs retained
52.4% of the MH bulk-ESS efficiency and took 86.5 s versus 57.4 s. Because the
timings include the external R–Python bridge, ESS per target evaluation is the
primary comparison.

DREAMzs therefore offered no advantage for these low-dimensional targets, and
we retained MH without adding a DREAM dependency. This conclusion is limited
to the tested cases; DREAM may be advantageous for higher-dimensional or
genuinely multimodal problems. The revised manuscript also specifies the
pilot-estimated fixed correlated proposal, multiple-chain design, and
prespecified convergence checks used for MH.

### Manuscript changes and evidence

- Bayesian methods: specify the MH proposal, multiple-chain design, and
  diagnostic interpretation; DREAM is defined at first occurrence.
- Sect. 3.3 and the field applications retain the campaign-specific split-R-hat
  and ESS evidence.
- The matched comparison records common diagnostics, starts, seeds, manifests,
  hashes, chains, and failures. No canonical result was replaced.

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
PyAges EPM and DM cases with relative L1 and relative L2, while holding the
observations, bounds, starts, Powell optimizer, and numerical settings fixed.
TracerLPM was not rerun.

Relative L2 gave a smaller mean-age error in 288 cases, versus 187 for L1 and
five ties; median errors were 1.8 and 2.1 yr (Holm-adjusted paired Wilcoxon
p = 2.7 × 10⁻⁶). The second-parameter results did not differ significantly
(p = 0.181). Relative L1 reduced the median between-software mean-age
difference from 0.51 to 0.32 yr but did not remove the larger discrepancies.
Thus, the objective explains part, but not all, of the cross-software
difference, and neither objective is uniformly superior.

### Manuscript changes and evidence

- Methods and Results: add the controlled L1/L2 design, paired tests, and
  parameter-recovery results.
- Appendix B: reports Table B1, Figure B1, boundary counts, and the six retained
  local-minimization exceptions.
- The complete paired results are mapped to `s3_1_tracerlpm`.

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

We characterized the shifted-exponential posterior using the retained PyAges
1.0.2 samples; no chain was rerun. The 18 ordinary configurations use the five
final 10,000-iteration chains (39,995 retained samples), and case 10 uses only
the five extended 20,000-iteration chains (79,995 samples). MTT = μ + t0 was
calculated for every paired draw.

Across the 19 configurations, the median Pearson and Spearman correlations
between μ and t0 are −0.951 and −0.949. Median posterior standard deviations
relative to the generating values are 32.1% for μ, 26.6% for t0, and 8.6% for
MTT; the corresponding relative half-widths of the 10–90% intervals are 40.8%,
34.2%, and 11.0%. Thus, μ and t0 compensate along an equifinal ridge, while
MTT is better constrained. In case 9, Pearson r = −0.9711 and the MTT median is
40.27 yr (10–90% interval: 37.90–43.74 yr).

No stable separated modes were found across smoothing levels, individual
chains, and joint posteriors. Three μ marginals show smoothing-sensitive
shoulders, so the assessment remains exploratory. Zhang et al. (2018) was
added as methodological context, not as evidence of multimodality here.

### Manuscript changes and evidence

- Sect. 3.3 and Figure 3: quantify the dependence and show the joint ridge,
  marginals, and derived MTT posterior for case 9.
- Appendix C: adds the smoothing and chain-sensitivity assessment, Table C1,
  and the 19-case conclusion; Zhang et al. (2018) was added.
- The full post-processing is mapped to `s3_2_shifted_exponential`.

## Reviewer 1 — Major comment 5: TracerLPM comparisons at the field sites

### Reviewer comment

<div style="color: #0000FF;">

Sections 4.1 and 4.2. I suggest including results from established tools, such
as TracerLPM, in the Holten and Ploemeur applications. Such comparisons would
provide stronger evidence of the practical advantages and reliability of
PyAges.

</div>

### Response

The synthetic benchmark in Sect. 3.2 provides the direct PyAges–TracerLPM
cross-check. Holten and Ploemeur address different field questions, so we did
not repeat them with TracerLPM without a separate controlled design.

At Holten, PyAges is compared with the four-bin interpretation published by
Visser et al. (2013): across 28 fractions, the mean and median absolute
differences are 0.0055 and 0.0038, the RMSE is 0.0070, and the maximum is 0.018.
These fractions are an external interpretation, not measurements of the true
age distribution. At Ploemeur, the model is held fixed while a 2014–2015 window
is compared with the full record. The longer record resolves an ambiguity at
F09 and reveals persistent tracer discrepancies at F11.

The USGS dataset discussed under RC2-M4 provides a more direct field setting
with published TracerLPM interpretations. Its results remain conditional
comparisons, not independent validation of groundwater age.

### Manuscript changes and evidence

- Sect. 4 distinguishes the Holten external comparison from the Ploemeur
  observation-period experiment and reports their main limitations.
- The Discussion separates forward verification, cross-software inversion,
  field reproduction, and temporal sensitivity.
- No new TracerLPM inversion was performed for Holten or Ploemeur.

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

We tested the proportional-error assumption with sigma_i = r |Cobs,i| and
r = 0.10, 0.20, and 0.30 for the four Ploemeur calibrations, holding all other
inputs and MCMC settings fixed. The 20% value is presented as a pragmatic
intermediate scale, not a universal instrumental precision or optimum.

All 12 ensembles met the convergence criteria (maximum split-R-hat = 1.00453;
minimum bulk and tail ESS = 1,526 and 1,483). Across 10–30%, the ordering of the
full-record and 2014–2015 calibrations was unchanged at both wells. At F09, the
full-record t50 medians were 1.55, 4.18, and 6.48 yr, versus 15.12, 13.29, and
13.59 yr for the short window. At F11, the full-record median remained near
85 yr, while the short-window median decreased from 59.37 to 55.80 yr.

The qualitative comparison therefore persists through 30%, although the
absolute F09 estimate becomes less stable and the F11 mismatch remains. This
upper tested value is not a universal failure threshold, and convergence alone
does not establish model adequacy or identifiability.

### Manuscript changes and evidence

- Sect. 4.2 and the Discussion report the rationale, sensitivity result, and
  distinction between convergence, stability, and model adequacy.
- Appendix D2 gives the 10/20/30% design, intervals, and field interpretation.
- Complete results are mapped to `s4_2_ploemeur`; no archived chain was changed.

## Reviewer 1 — Major comment 7: use of posterior medians

### Reviewer comment

<div style="color: #0000FF;">

The authors primarily report posterior medians rather than means. Please
explain the rationale for this choice and whether it is related to the
skewness or other characteristics of the posterior distributions.

</div>

### Response

We use the posterior median because it pairs with the reported quantile
intervals and is less influenced by skewed or boundary-truncated tails. This
is a reporting convention, not a claim that the mean is generally inferior.

Marginal medians are not combined as a joint optimum. Derived quantities are
computed for every retained draw before summarization; for example,
MTT(s) = μ(s) + t0(s). Joint samples and distributional figures retain the
uncertainty and dependence information.

### Manuscript changes and evidence

- Bayesian methods: give the rationale and limitations of the median.
- Sect. 3.3 and Appendix C: state that derived MTT is calculated row by row.
- Figure 3 and the field figures retain distributional or interval information.

## Reviewer 1 — Minor comments

All 13 minor comments are closed in tracked revision r050. The comments are
reproduced verbatim in blue.

### Minor comment 1 — meaning of “within 0.02”

<div style="color: #0000FF;">

L23: The expression “within 0.02” is ambiguous. Please clarify what this value
represents and whether it is dimensionless.

</div>

The Abstract now identifies 28 dimensionless age fractions and reports the
maximum absolute difference as 1.8 percentage points; Sect. 4.1 gives the
equivalent value, 0.018.

### Minor comment 2 — official name of mesas.py

<div style="color: #0000FF;">

L59: “mesas.py” appears to be a Python filename rather than a formal software
name. Please use the official name of the algorithm or software package.

</div>

The Introduction now identifies mesas.py as a Python package, consistently
with its official name and cited publication.

### Minor comment 3 — definitions of abbreviations

<div style="color: #0000FF;">

L62, L109-110, and L175: Please define TTD, CFCs, SF₆, pptv, and YAML at their
first occurrence.

</div>

TTD, CFCs, SF₆, pptv, and YAML are now expanded at first occurrence.

### Minor comment 4 — definition of DREAM

<div style="color: #0000FF;">

L65: Please avoid using DREAM without defining the acronym. Alternatively, use
the more general term MCMC where appropriate.

</div>

DREAM is now expanded at first occurrence as DiffeRential Evolution Adaptive
Metropolis; MCMC is used for the broader class.

### Minor comment 5 — name of the residual metric

<div style="color: #0000FF;">

L137: Would RMSE, or more precisely a normalized RMSE, be a more appropriate
designation for the reported metric?

</div>

The metric is now defined as the dimensionless RMS of standardized residuals,

`RMS_norm(theta) = sqrt(J(theta) / m)`.

The text distinguishes it from both concentration RMSE and reduced chi-square.

### Minor comment 6 — original Gelman–Rubin reference

<div style="color: #0000FF;">

L153: Please consider citing the original Gelman-Rubin convergence-diagnostic
literature in addition to the more recent references.

</div>

Gelman and Rubin (1992) is now cited alongside Vehtari et al. (2021). The
methods briefly define split-R-hat and ESS and interpret each value against the
threshold specified for its campaign.

### Minor comment 7 — module interactions

<div style="color: #0000FF;">

Section 2.2: Although Figure 1 provides an overview of the toolkit, a more
detailed diagram illustrating the functions and interactions of the individual
modules would improve clarity.

</div>

Figure 1 now shows the route from tracer and LPM components through convolution
to calibration and posterior output, with consistent categories and notation.
Sect. 2.2 explains the shared interfaces and extension routes without turning
the overview into a detailed software-architecture diagram.

### Minor comment 8 — position of the integration formulation

<div style="color: #0000FF;">

Section 2.2.4: The CDF-partial-first-moment integration scheme is part of the
theoretical and numerical formulation. I suggest moving its description closer
to Equation (1).

</div>

The formulation is now introduced immediately after the convolution equation;
the full interval equations and discretization details remain in the numerical
subsection and Appendix A.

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

Percentages now consistently omit the space before the percent sign throughout
the text, tables, captions, and appendices.

### Minor comment 11 — square-root formatting

<div style="color: #0000FF;">

L352: The mathematical formatting of the square-root expression should be
improved.

</div>

The expression is now a mathematical radical in the definition of `RMS_norm`;
Figure 3 labels and defines the surface as `sqrt(J/4)`.

### Minor comment 12 — field-case wording

<div style="color: #0000FF;">

L360: Consider using “the Holten case” and “the Ploemeur case” for clearer
references to the field applications.

</div>

The field section now uses “the Holten case” and “the Ploemeur case”.

### Minor comment 13 — two-year unsaturated-zone delay

<div style="color: #0000FF;">

L377-378: The description of the unsaturated-zone transit time is unclear.
Please clarify the physical meaning of the assumed two-year delay and
explicitly define the variable “a”.

</div>

The Holten methods define `a` as saturated-zone age and evaluate tritium input
at `t - a - 2`. The additional two years represent prescribed unsaturated-zone
transit before recharge, including tritium decay and tritiogenic ³He
production.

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

Appendix E and Table E1 compare the documented scope of PyAges 1.1,
PyTracerLab 0.2.9, and TracerLPM 1.1.0 across tracer and LPM support, numerical
methods, calibration, extension, reproducibility, and verification evidence.
No direct PyAges–PyTracerLab performance test was performed.

PyTracerLab provides a graphical interface and more samplers; release-specific
statements are based on its versioned package and documentation. DREAM is
listed as a feature, not as evidence of greater efficiency, and our separate
DREAMzs–MH comparison did not test PyTracerLab. TracerLPM is presented as an
established USGS Excel/Solver workflow, without ranking the tools' scientific
validity or future maintenance.

The PyAges entries are supported by 270 independent forward cases, 480 paired
inversions, sensitivity analyses, and field examples. General numerical work
is delegated to NumPy and SciPy, while PyAges handles the tracer and LPM
interfaces, convolution, validation, and run records.

### Manuscript changes and evidence

- Appendix E and Table E1 separate feature availability from scientific
  qualification and report 19 PyAges LPM definitions.
- The Introduction and Discussion connect the design choices to the numerical
  evidence; the DREAMzs comparison is not attributed to PyTracerLab.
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

We agree that verification alone does not demonstrate practical value. We
therefore added a discretization comparison for narrow shifted-exponential
distributions, complementing the 270-case forward verification.

With fixed-grid Simpson integration, changing the minimum transit time moves
the sharp start of the density across successive grid nodes. The sampled
density then changes discontinuously, producing artificial saw-tooth
oscillations in the predicted concentration. For an exponential scale of
0.1 yr, the largest error over the tested minimum transit times was about 380%
with 200 intervals and 55% with 1,000 intervals. The adaptive and
CDF–partial-first-moment results remained smooth.

For an exponential scale of 0.1 yr, limiting the largest fixed-grid error to
about 1%, 0.1%, and 0.01% required approximately 56,000, 625,000, and 5,000,000
Simpson intervals. The CDF–partial-first-moment calculation used the same 312
tracer-grid edges and was about 6, 70, and 570 times faster on the test machine.
These hardware- and implementation-dependent values are not general speedup
factors.

The analysis was extended to 41 parameter sets from all 12 continuous LPM
families. At a 0.1% target, 38 cases reached the requested accuracy with at
most 500,000 cells, whereas three cases with boundary peaks or heavy tails did
not. Very fine regular grids were mainly required when a support boundary
moved or the density formed a sharp but integrable boundary peak. Conversely,
narrow inverse-Gaussian and lognormal cases with smooth internal peaks reached
the target with 500 cells. The result is therefore controlled numerical
performance in specified difficult regimes, not a universal timing advantage.
The inversion, sensitivity, and field analyses separately test parameter
recovery, identifiability, and workflow-level value.

### Manuscript changes and evidence

- Sect. 3.1 now presents the moving-support experiment, Figure 2, the 380% and
  55% fixed-grid errors, and the accuracy-dependent cost ratios.
- Appendix A distinguishes forward verification from numerical regularity and
  repeated-evaluation cost.
- Appendix A4 summarizes numerical performance across the 41-case, 12-family
  qualification, including counterexamples and limitations, without presenting
  a general timing optimum.
- The Discussion and Appendix E relate the common operator to controlled
  inference changes without claiming a general speed advantage.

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

We now state how hydrogeological information enters both field analyses. At
Holten, long well screens motivate an age mixture; the four age classes,
two-year vadose-zone delay, tracer corrections, and old-water end member are
taken from the published interpretation before calibration. The alternative
Dirichlet prior tests one remaining assumption.

At Ploemeur, the shifted-exponential model is fixed while the observation
period changes. The longer record reduces ambiguity at F09 but reveals
persistent tracer discrepancies at F11; convergence is not treated as model
adequacy. We did not test sensitivity to pumping, recharge, aquifer geometry,
or future hydroclimatic conditions.

### Manuscript changes and evidence

- Sect. 2.1, Sect. 4.1, and Appendix D1 make the hydrogeological inputs and
  prior-sensitivity assumptions explicit.
- Sect. 4.2 and the Discussion separate the observation-period contrast from a
  complete hydrogeological reinterpretation and retain the unsuccessful F11 fit.
- The revision does not claim that PyAges identifies a uniquely correct TTD.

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

### Response — USGS–TracerLPM reproduction and identifiability study

We followed the reviewer's suggestion by auditing the associated USGS release
and extending the evaluation to every individual TracerLPM reference
calculation that could be reconstructed under a documented numerical contract.
The published interpretations are treated as conditional reference
calculations, not as independent measurements of groundwater age. Of 1,138
available reference calculations, 900 were individually evaluable. We excluded
202 composite references because their component calculations or weights were
not reported and 36 references because the information required for
reconstruction was incomplete.

At the published parameter values, all 900 eligible forward calculations were
reproduced below the prespecified threshold of 0.25 RMS observation-error
units. Standard PyAges calculations reproduced 705 cases. The remaining 195
required explicit historical-compatibility settings: piecewise-constant input
histories and backward extension of the oldest value for 162 cases, including
six with a recovered physical unsaturated-zone delay, and the historical
TracerLPM dispersion-model implementation for 33 cases.

We then performed bounded multi-start optimization of all 900 cases with both
L-BFGS-B and Powell, using the historical relative-L1 objective and an
uncertainty-weighted chi-square objective. Parameter distance was calculated as
the RMS parameter offset normalized by each allowed range. For 831 of 900 cases
(92.3%), both objective-specific optima remained within 5% of the published
parameter point. At least one optimum exceeded this threshold in 11 of 527
one-parameter cases, 44 of 336 two-parameter cases, and 14 of 36
three-parameter cases; the single four-parameter case remained below it. Since
the forward calculations agreed in all cases, the increasing displacement with
model dimension indicates flat or alternative minima and parameter
compensation rather than disagreement between the forward implementations.

MCMC was used separately to characterize the extent and geometry of compatible
parameter regions in the 705 standard-replay cases. Ordinary multi-chain
Metropolis–Hastings met the predefined USGS criteria in 470 cases (66.7%): 441
of 464 one-parameter cases, 29 of 223 two-parameter cases, and none of the 18
three-parameter cases. Adaptive parallel tempering was then applied to a
233-case science cohort drawn from the 235 ordinary-MH failures; the other two
eligible failures were retained as positive controls. At the common tempering
budget, 170 of 233 science cases (73.0%) and both controls qualified, increasing
the qualified total to 642 of 705 (91.1%).

We subsequently ran longer, targeted extensions for 22 unresolved cases
selected from the common-budget diagnostics. Twenty-one qualified, giving a
consolidated total of 663 of 705 (94.0%): 464 of 464 one-parameter, 188 of 223
two-parameter, and 11 of 18 three-parameter cases. The 42 remaining
non-qualified cases were all multidimensional. Because these extensions were
selected after inspection and the ordinary and tempered protocols used
different computational budgets, the result is not presented as an equal-cost
sampler comparison.

Qualification was interpreted as evidence of sufficient numerical precision,
not of a narrow or unique posterior. Detailed objective-surface reconstructions
showed long, curved or boundary-following valleys, and the best direct
optimization had a lower exact relative-L1 objective than the best tempered
draw in all nine mapped cases. We therefore separate optimization quality,
posterior geometry, and Monte Carlo convergence. The results show that forward
agreement and a reproducible minimum do not imply that the observations
separately identify every model parameter.

### Manuscript changes and evidence

- The Abstract now identifies the 900-case USGS–TracerLPM evaluation and its
  principal distinction between forward reproduction and identifiability.
- Sect. 4.3 documents the eligibility boundary, the 900 forward calculations,
  the two-objective deterministic analysis, and the 705-case posterior study.
  It reports ordinary MH, the common-budget tempered rescue, and the selected
  longer extensions as distinct stages, including non-qualified and boundary
  cases.
- The Discussion and Conclusion distinguish numerical reproducibility from
  observational identifiability and avoid treating the published
  interpretations as independent ground truth.
- Appendix E now includes the USGS study in the version-specific evidence map;
  the two USGS references were added to the bibliography.
- Source files, compatibility decisions, parameter mappings, configurations,
  deterministic outputs, chains, diagnostics, and unsuccessful cases are
  retained in the reproducibility records.

<!-- Internal decision required before submission:
RC2-M4 is addressed in tracked revision r081, but the manuscript text must be
updated from the ordinary-MH-only endpoint to the completed tempered analysis.
Authors must approve the distinction between the 642/705 common-budget endpoint
and the 663/705 consolidated endpoint after selected extensions. Do not describe
the published interpretations as ground truth, infer a national applicability
range, or claim equal-cost sampler superiority. Revision r081 does not yet add
the previously proposed synthesis figure or a dedicated USGS appendix; decide
whether the archived case-level evidence is sufficient before final pagination.
-->

## Reviewer 2 — Minor comments

All three corrections are present in tracked revision r050; the comments are
reproduced verbatim in blue.

### Minor comment 1 — missing `t0` symbols in Table 4

<div style="color: #0000FF;">

Page 18, Table 4 caption, lines 333–335: Several occurrences of t_{0} are
missing, leaving “across μ, , and MTT,” “MTT = μ+,” and “summaries of μ and”.
Please restore the missing symbols and check mathematical notation throughout
the manuscript.

</div>

The missing `t0` symbols were restored in Table 4; the caption now consistently
uses `mu`, `t0`, and `MTT = mu + t0`.

### Minor comment 2 — Appendix cross-reference

<div style="color: #0000FF;">

Page 41, line 765: “Fig. C1” should be “Fig. D1.”

</div>

The reference to Fig. C1 was corrected to Fig. D1.

### Minor comment 3 — tritiogenic ³He terminology

<div style="color: #0000FF;">

Page 20, line 376: Please replace “Tritogenic ³He” with “tritiogenic ³He,”
consistent with the terminology elsewhere.

</div>

“Tritogenic ³He” was replaced with “tritiogenic ³He” throughout.
