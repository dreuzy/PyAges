# R068 streamlining pass for the PyAges 1.1 manuscript

## Scope and editorial rule

This is a read-only editorial assessment of the accepted text of r068. It does
not alter the manuscript. The objective is to shorten the article without
removing a scientific qualification, a numerical result, or an argument added
in response to the reviewers.

The current manuscript contains approximately 8,200 words of top-level prose,
captions, and appendices before the references, excluding most table-cell and
equation content. A conservative pass can remove about 400–500 words. A broader
but still defensible pass can remove about 650–800 words, likely reducing the
document by roughly two to three pages without changing its structure.

For a future Word revision:

- reviewer-requested material should remain inside its existing tracked
  insertion, with the shorter wording substituted in that insertion;
- purely editorial compression should be integrated directly without new
  tracked changes;
- Appendix A and Table E1 should remain visibly new because they directly
  answer Reviewer 2.

## High-confidence reductions

| Location | Current issue | Recommended action | Approximate saving | Reviewer risk |
|---|---|---:|---:|---|
| End of Introduction | Repeats the abstract and the opening of Sect. 2.2 | Compress the description of the architecture and delete the section roadmap | 25–30 words | Low; retain the shared forward calculation |
| Opening of Sect. 2 | Generic roadmap | Replace two sentences with one short sentence | 20 words | None |
| Text after Table 1 | The mixed model and mean definitions are stated twice | Use one compact definition per model | 35–45 words | None |
| Tracer extension, Sect. 2.2.2 | Exact file layout duplicates the public documentation | Retain the three loading routes, source checks, name-conflict checks, and unit contract; remove `<name>/<name>.yaml` and `recharge.csv` details | 25–30 words | Low; reviewer-requested extensibility remains |
| LPM extension, Sect. 2.2.3 | Two consecutive paragraphs repeat registration and workflow reuse | Merge them and state the extension contract once | 35–45 words | Low; retain CDF, partial first moment, and tests |
| Grid construction, Sect. 2.3.1 | Repeats Appendix A1 | Keep the principle in the main text and leave criteria and fallbacks in Appendix A1 | 30–40 words | Low; the numerical method remains explicit |
| Sect. 3 overview | Repeats the abstract’s three-stage test inventory | Keep only the role of each benchmark | 20–25 words | Low |
| Sect. 3.1 interpretation | “Same overall interpretation”, “broadly comparable”, and “broad consistency” repeat one conclusion | State consistency once, followed by the noise and objective qualifications | 45–55 words | Low; all reviewer conclusions remain |
| Sect. 3.2 and Table 4 caption | Appendix C contents are listed twice | Keep the cross-reference in the paragraph and delete it from the caption | 15 words | None |
| Sect. 3.2 and Fig. 2 caption | Case-9 values are given in both the text and caption | Keep aggregate 19-case values in the text and case-9 values in the caption | 55–75 words | Low; RC1-M4 evidence remains complete |
| Discussion opening | Announces the three subsections immediately before their headings | Delete the paragraph | 33 words | None |
| Sect. 5.2, Ploemeur | Repeats results and Appendix D2 | Retain only the distinction among convergence, fit, identifiability, and robustness | 20–30 words | Low |
| Sect. 5.3 opening | Repeats the benchmark inventory | Shorten to the distinct question answered by each benchmark | 15–20 words | Low; this distinction answers RC1-M5 |
| Appendix E introduction | Repeats the title and Table E1 caption | Delete the introductory paragraph; the caption already defines the table | 31 words | None; Table E1 remains intact |
| Code and data availability | The roles of GitHub and Zenodo are explained twice | State them once and keep the release, archive, tag, and data-access facts | 20–30 words | Low |

## Detailed high-confidence proposals

Each item below gives the exact accepted wording in r068, the proposed shorter
wording, and the editorial reason for the change. The comment also states how
the change should be handled in the tracked manuscript.

### 1. End of the Introduction

**Text before (77 words)**

> PyAges addresses this need through a modular architecture in which tracer
> inputs, transit-time models, and inversion settings can be changed
> independently. Deterministic calibration and Bayesian sampling use the same
> CDF–partial-first-moment forward calculation. PyAges can be called from Python
> or the command line and integrated into larger workflows for preparing tracer
> inputs or analysing simulated concentrations and posterior samples. The
> following sections describe this architecture and assess the workflow across
> synthetic benchmarks and applications to natural groundwater systems.

**Text after (approximately 50 words)**

> PyAges uses a modular architecture in which tracer inputs, transit-time
> models, and inversion settings can be changed independently while
> deterministic calibration and Bayesian sampling retain the same
> CDF–partial-first-moment forward calculation. It can be called from Python or
> the command line and integrated into larger analysis workflows.

**Comment**

The final roadmap sentence repeats information already given in the abstract
and at the start of the methods. The proposed wording retains the three points
that matter for the reviewers: modularity, a common forward calculation, and
integration into larger workflows. Because the paragraph is reviewer-facing,
the shorter wording should replace the text inside the existing tracked
insertion rather than create a new revision.

### 2. Opening of Sect. 2

**Text before (41 words)**

> This section first introduces the lumped-parameter representation of tracer
> transport and the Bayesian formulation of the inverse problem. It then
> describes the software architecture and the interfaces for tracers and LPMs,
> followed by the numerical methods used for convolution and calibration.

**Text after (approximately 20 words)**

> We first present the LPM and Bayesian formulations, then the software
> interfaces and numerical methods used for convolution and calibration.

**Comment**

This is a purely editorial reduction of a section roadmap. No scientific
content or reviewer response is removed. It should be integrated directly,
without a new tracked change.

### 3. Parameterizations after Table 1

**Text before (129 words)**

> The parameterizations in Table 1 are those implemented in PyAges and used
> consistently throughout the manuscript. For the shifted exponential
> distribution, *μ* denotes the exponential timescale and the mean transit time
> is *μ* + *t₀*. For the inverse Gaussian, *μ* and *σ* denote the mean and
> standard deviation, respectively; for the shifted inverse Gaussian, the total
> mean transit time is *μ* + *t₀*. In the double-Dirac formulation, *μ₂*
> denotes the additional delay between the first and second Dirac components,
> so that the second Dirac component occurs at *μ₁* + *μ₂*. The mixed
> Dirac-shifted-exponential model contains a discrete mass *r* at *μ₁* and a
> normalized continuous component of mass 1 − *r* beginning at *μ₁* + *t₀*.
> In the mixed Dirac-shifted-exponential model, *μ₂* is the exponential scale
> and mean measured from the lower support *μ₁* + *t₀*; the mean age of the
> continuous component is therefore *μ₁* + *t₀* + *μ₂*.

**Text after (approximately 90 words)**

> The parameterizations in Table 1 are used throughout the manuscript. For the
> shifted exponential, *μ* is the exponential timescale and
> MTT = *μ* + *t₀*. For the inverse Gaussian, *μ* and *σ* are the mean and
> standard deviation; adding *t₀* shifts the MTT to *μ* + *t₀*. In the
> double-Dirac model, *μ₂* is the delay between the two masses. The mixed
> Dirac–shifted-exponential model combines a mass *r* at *μ₁* with a continuous
> component of mass 1 − *r* beginning at *μ₁* + *t₀*; its mean is
> *μ₁* + *t₀* + *μ₂*.

**Comment**

The current text defines the support and exponential scale of the mixed model
twice. The shorter version preserves each parameter meaning and each mean
relationship. This is editorial compression and can be integrated directly;
the notation must remain identical to Table 1.

### 4. File-based tracer definitions

**Text before (80 words)**

> File-based tracer definitions may be included in PyAges, read from a
> project-specific data directory, or provided by an independently installed
> package through `pyages.tracers`. PyAges records the source of installed
> definitions and rejects duplicate tracer names. In each case, a tracer named
> `<name>` is defined by `<name>/<name>.yaml`, with `recharge.csv` loaded when
> requested by that file. PyAges does not convert physical units: observation
> and modeled-tracer unit labels must match exactly before calibration, and the
> underlying values must be prepared on consistent scales.

**Text after (approximately 50 words)**

> File-based tracer definitions may be distributed with PyAges, loaded from a
> project-specific directory, or supplied by an installed package through
> `pyages.tracers`. PyAges records their source and rejects duplicate names. It
> does not convert physical units: observation and modeled-tracer unit labels
> must match before calibration, and values must be prepared on consistent
> scales.

**Comment**

The proposal retains the three loading routes, source traceability,
name-conflict checks, and the unit limitation requested by the reviewers. Only
the exact directory layout is removed from the manuscript because it is
maintained in Read the Docs. The reviewer-facing substance should remain in
the existing tracked insertion; the removal of file-layout detail need not
appear as a new tracked revision.

### 5. LPM extension contract

**Text before (153 words in two paragraphs)**

> The built-in continuous LPM families provide analytical or vectorized
> expressions for both the CDF and the partial first moment. If an external
> model provides a CDF but no partial first moment, PyAges can use a numerical
> fallback, although this is less efficient for long repeated calibrations.
> Model-specific configuration files store parameter bounds, prior definitions,
> initial values, and proposal settings. Independent packages can make LPM
> definitions available through `pyages.lpms`. PyAges records their source and
> rejects duplicate model names; accepted models then use the standard
> convolution and calibration workflow.
>
> Adding a transit-time distribution requires defining its parameterization and
> distribution functions and registering it through the shared LPM interface;
> the tracer, convolution, and calibration layers remain unchanged. Efficient
> repeated use benefits from a vectorized CDF and an analytical or vectorized
> partial first moment. Dedicated tests check normalization, moments,
> CDF–quantile consistency, and convolution behavior. Implementation guidance
> is maintained at https://pyage-gw.readthedocs.io/en/stable/ and archived with
> the PyAges 1.1 release.

**Text after (approximately 105 words)**

> Built-in continuous LPMs provide analytical or vectorized CDFs and partial
> first moments. If an external model supplies only a CDF, PyAges can use a
> numerical partial-first-moment fallback, although repeated calibration is
> less efficient. External packages register LPMs through `pyages.lpms`; PyAges
> records their source, rejects duplicate names, and uses accepted models in
> the standard convolution and calibration workflow. Adding a distribution
> therefore requires its parameterization and distribution functions, not
> changes to the tracer or calibration layers. Efficient implementations use a
> vectorized CDF and, preferably, an analytical or vectorized partial first
> moment. Dedicated tests cover normalization, moments, CDF–quantile
> consistency, and convolution behavior; implementation guidance is maintained
> in the archived documentation.

**Comment**

The two current paragraphs repeat registration, reuse of the common workflow,
and the requirements for an efficient implementation. The proposal states the
extension contract once while retaining the numerical fallback, provenance,
duplicate-name rejection, testing requirements, and documentation. These
points directly answer the reviewers and should stay within the existing
tracked insertion.

### 6. Grid construction in Sect. 2.3.1

**Text before (99 words)**

> For continuous LPMs, the tracer-response age grid is constructed from the
> input-history nodes for each sampling date and is independent of the LPM
> parameters. For conservative time-series tracers, *Kτ* is affine between
> successive input nodes, so Eq. (8) is exact on those intervals. When tracer
> transformations such as radioactive decay introduce additional nonlinearity,
> PyAges refines the grid locally; retained intervals use Eq. (8) when the
> midpoint confirms near-linearity and otherwise use a midpoint contribution.
> The grid is constructed once for each tracer–sampling-date pair and reused
> throughout calibration. The adaptive refinement criterion, default
> tolerances, and fallback are detailed in Appendix A1.

**Text after (approximately 60 words)**

> For continuous LPMs, the age grid is built from the tracer-input nodes for
> each sampling date and is independent of the LPM parameters. Equation (8) is
> exact between nodes for conservative time-series tracers. Transformations
> such as radioactive decay trigger local refinement. The grid is prepared once
> per tracer–sampling-date pair and reused throughout calibration; Appendix A1
> gives the refinement criterion, tolerances, and fallback.

**Comment**

The operating principle remains in the main text, while the implementation
criterion and fallback remain in Appendix A1. This avoids explaining the same
algorithm twice without weakening the numerical argument. The compression is
editorial and does not require a new tracked change.

### 7. Overview of Sect. 3

**Text before (78 words)**

> The numerical assessment proceeds from isolated calculations to complete
> inference workflows. The forward operator is first checked against
> independent calculations in 270 synthetic cases spanning piston flow,
> exponential mixing, exponential piston-flow, and dispersion models. The
> inverse workflow is then compared with TracerLPM on independently generated
> four-tracer datasets; a paired L1/L2 analysis isolates sensitivity to the
> objective. A separate Bayesian benchmark examines posterior correlation and
> identifiability. Together, these tests cover numerical accuracy, parameter
> recovery, inverse sensitivity, and posterior behavior.

**Text after (approximately 45 words)**

> The assessment moves from the forward calculation to complete inference.
> Independent calculations test numerical accuracy; paired PyAges–TracerLPM
> inversions and an L1/L2 analysis test parameter recovery and objective
> sensitivity; and a separate Bayesian benchmark examines posterior correlation
> and identifiability.

**Comment**

The exact campaign sizes and model families are stated in the abstract and the
following subsections. This shorter roadmap keeps the distinct purpose of each
test without repeating that inventory. It is editorial compression and can be
integrated directly.

### 8. Interpretation of the PyAges–TracerLPM benchmark

**Text before (157 words)**

> Across the benchmark, PyAges and TracerLPM lead to the same overall
> interpretation of parameter recoverability. In the controls with 0% added
> noise, PyAges reproduces the generating values to numerical precision,
> whereas small deviations remain in the native TracerLPM workflow. With added
> noise, the two implementations yield broadly comparable point estimates, and
> neither is uniformly superior when parameter recovery and common residual
> metrics are considered together. Mean transit time remains substantially more
> robust to increasing added noise than the second model parameter, whose
> recovery deteriorates rapidly between 1 and 5% noise and becomes increasingly
> poorly recovered at higher noise levels. Because the native objectives
> differ, a lower data-misfit value for a particular noisy realization does not
> by itself indicate better recovery of the generating parameters. Common
> residual metrics and parameter mappings are given in Appendix B. Overall, the
> comparison supports broad consistency in point estimates; Sect. 3.2 examines
> uncertainty and parameter dependence that a single optimum cannot show.

**Text after (approximately 105 words)**

> PyAges and TracerLPM support the same overall interpretation of parameter
> recoverability. With no added noise, PyAges reproduces the generating values
> to numerical precision, whereas small deviations remain in the native
> TracerLPM workflow. With added noise, both yield comparable point estimates:
> mean transit time is more robust than the second model parameter, whose
> recovery deteriorates sharply above 1% noise. Because the native objectives
> differ, a lower data misfit does not by itself indicate better recovery.
> Appendix B gives common residual metrics and parameter mappings; Sect. 3.2
> examines uncertainty and parameter dependence that a single optimum cannot
> show.

**Comment**

The current paragraph expresses the same consistency conclusion three times.
The proposal retains the zero-noise result, the effect of added noise, the
greater robustness of MTT, the objective-function qualification, and both
cross-references. These are the elements needed for the reviewer response; the
shorter wording should replace the corresponding content within the existing
tracked revision.

### 9. Table 4 caption and Appendix C cross-reference

**Text before (55 words)**

> Table 4. Mean-transit-time posterior summaries and minimum ESS across *μ*,
> *t₀*, and MTT for the 19 shifted-exponential synthetic configurations.
> MTT = *μ* + *t₀* is calculated sample by sample from the joint posterior.
> Full marginal summaries of *μ* and *t₀* and 2.5–97.5% MTT intervals are
> provided in Appendix C. Posterior MTT values are rounded to 0.1 yr.

**Text after (approximately 38 words)**

> Table 4. Mean-transit-time posterior summaries and minimum ESS across *μ*,
> *t₀*, and MTT for the 19 shifted-exponential synthetic configurations.
> MTT = *μ* + *t₀* is calculated sample by sample from the joint posterior.
> Posterior MTT values are rounded to 0.1 yr.

**Comment**

The preceding paragraph already directs the reader to Appendix C for the full
marginal summaries and intervals. Removing the duplicate sentence from the
caption loses no information and can be integrated directly without a new
tracked change.

### 10. Main interpretation of the 19-case Bayesian benchmark

**Text before (188 words)**

> The 8% observational uncertainty is amplified substantially in the individual
> shifted-exponential parameters. Across the 19 configurations, the median
> posterior standard deviations relative to their target values are 32.1% for
> *μ*, 26.6% for *t₀*, and 8.6% for MTT. The corresponding median half-widths
> of the central 10–90% intervals are 40.8%, 34.2%, and 11.0%. The median Pearson
> and Spearman correlations between *μ* and *t₀* are −0.951 and −0.949.
> Their contributions can therefore compensate along an equifinal ridge while
> their sum remains better constrained. Figure 2 illustrates this trade-off for
> *μ* = 10 yr and *t₀* = 30 yr: Pearson *r* = −0.9711, and MTT has a median
> of 40.27 yr with a central 10–90% interval of 37.90–43.74 yr. Checks across
> smoothing levels and individual chains found no stable separated modes; the
> few shoulders changed with smoothing. Identifiability is weakest for very
> small parameter values and some high-shift cases, even though their best-fit
> normalized residuals are nearly zero. The posterior samples reveal the
> corresponding compensation between *μ* and *t₀* and show that MTT remains
> better constrained. This illustrates the value of multi-chain MCMC for
> distinguishing a close fit from an identifiable parameterization.

**Text after (approximately 110 words)**

> The 8% observational uncertainty is amplified in the individual
> shifted-exponential parameters. Across the 19 configurations, median
> posterior standard deviations relative to the targets are 32.1% for *μ*,
> 26.6% for *t₀*, and 8.6% for MTT; the corresponding median half-widths of the
> central 10–90% intervals are 40.8%, 34.2%, and 11.0%. Median Pearson and
> Spearman correlations between *μ* and *t₀* are −0.951 and −0.949, showing
> compensation along an equifinal ridge while MTT remains better constrained
> (Fig. 2). Smoothing and chain-specific checks identify no stable separated
> modes, only a few smoothing-sensitive shoulders. Identifiability is weakest
> for very small parameters and some high-shift cases despite near-zero
> best-fit residuals. Multi-chain MCMC therefore distinguishes a close fit from
> an identifiable parameterization.

**Comment**

All aggregate RC1-M4 evidence remains in the main text. The exact case-9
target, correlation, median, and interval are removed here because they remain
in the Figure 2 caption. The repeated statement that MTT is better constrained
is also reduced to one occurrence. This reviewer-requested analysis should
remain inside its existing tracked insertion.

### 11. Opening of the Discussion

**Text before (33 words)**

> PyAges was evaluated against independent calculations and through controlled
> changes to the inverse problem. We discuss what these tests establish about
> numerical stability, posterior identifiability, and the hydrogeological scope
> of the present implementation.

**Text after**

> [Delete the paragraph.]

**Comment**

The three following subsection headings already provide this roadmap, and the
same benchmark inventory appears in the abstract, Sect. 3, and the conclusion.
The paragraph contains no result or qualification. Its deletion should be
integrated directly without a new tracked change.

### 12. Ploemeur interpretation in Sect. 5.2

**Text before (53 words)**

> At Ploemeur, the 10–30% test preserved the qualitative full-record/window
> contrast but showed that the absolute F09 estimate depends on the error scale
> and that the F11 mismatch and bound influence persist. Convergence, fit,
> parameter identifiability, and stability of a derived quantity are therefore
> distinct diagnostics; these results do not demonstrate a time-varying TTD.

**Text after (approximately 28 words)**

> At Ploemeur, sensitivity to the error scale and the persistent F11 mismatch
> show that convergence, fit, parameter identifiability, and robustness of a
> derived quantity are distinct; they do not demonstrate a time-varying TTD.

**Comment**

The exact 10–30% results and parameter-bound observation already appear in
Sect. 4.2 and Appendix D2. The discussion needs only the diagnostic distinction
and the caution against inferring a time-varying TTD. Because that distinction
responds to the reviewers, the shorter wording should remain tracked.

### 13. Opening of Sect. 5.3

**Text before (59 words)**

> The benchmarks address complementary questions. Independent references test
> the forward calculation; the TracerLPM comparison tests inverse agreement and
> sensitivity to the objective function; Holten reproduces a published field
> interpretation; and Ploemeur tests temporal information and error assumptions.
> Their coherence across these levels shows both where the workflow is robust
> and where conclusions remain conditional on data or modeling choices.

**Text after (approximately 40 words)**

> Independent references test the forward calculation; TracerLPM tests inverse
> agreement and objective sensitivity; Holten reproduces a published field
> interpretation; and Ploemeur tests temporal information and error assumptions.
> Together, they show where the workflow is robust and where conclusions remain
> conditional on data or modeling choices.

**Comment**

The proposal removes the generic opening and compresses the final sentence
without changing the role assigned to any benchmark. This distinction directly
answers Reviewer 1, Major Comment 5 and should remain inside the existing
tracked insertion.

### 14. Appendix E introduction

**Text before (31 words)**

> Table E1 compares the documented capabilities and reported evidence for the
> software versions used in this revision. The full version-specific feature
> matrix and source links are maintained in the public documentation.

**Text after**

> [Delete the paragraph.]

**Comment**

The Appendix E title and Table E1 caption already identify the compared
software and versions, while the table itself distinguishes features from
scientific qualification. Table E1 and its conclusion remain visibly new and
tracked, so removing this introductory duplication does not weaken the answer
to Reviewer 2.

### 15. Code and data availability

**Text before (197 words)**

> PyAges is openly developed at https://github.com/dreuzy/PyAges and distributed
> under the CeCILL 2.1 license. The software version described in this
> manuscript is PyAges 1.1. Its annotated tag and matching archival record
> identify the source, locked computational environment, versioned inputs,
> fixed random seeds, execution manifests, scripts, machine-readable results,
> and provenance used for the analyses. The source used for the numerical
> campaigns in the original submission remains preserved by the public
> annotated tag 1.0 (https://github.com/dreuzy/PyAges/tree/1.0), which points to
> commit bc97d05f608f983b08df6d870cca72caa088d5e2. The CI workflow associated
> with that tag completed successfully, including tests on Python 3.12, 3.13,
> and 3.14, dependency checks, documentation and packaging checks, and
> TracerLPM validation. The corresponding immutable campaign package is
> archived at https://doi.org/10.5281/zenodo.22150863 (de Dreuzy, 2026). The
> PyAges 1.1 publication archive links this campaign record to the revised
> software, supporting material, and complete rerun of the simulations reported
> here. The exact Ploemeur observations used in this study are available through
> the H+ data record (INSU CNRS, 2005), and their use and redistribution for
> this study are authorized by the data providers. GitHub remains the
> development repository, while the Zenodo records provide immutable
> software-and-data archives. The manuscript case map, archived outputs, and
> common reproduction commands are documented at
> https://pyage-gw.readthedocs.io/en/stable/science/reproducibility.html.

**Text after (approximately 170 words)**

> PyAges is openly developed at https://github.com/dreuzy/PyAges and distributed
> under the CeCILL 2.1 license. The version described here is PyAges 1.1. Its
> annotated tag and archival record identify the source, locked computational
> environment, versioned inputs, fixed random seeds, execution manifests,
> scripts, machine-readable results, and provenance used for the analyses. The
> original campaign source remains preserved by the public annotated tag 1.0
> (https://github.com/dreuzy/PyAges/tree/1.0), which points to commit
> bc97d05f608f983b08df6d870cca72caa088d5e2. Its CI workflow completed tests on
> Python 3.12, 3.13, and 3.14, dependency checks, documentation and packaging
> checks, and TracerLPM validation. The corresponding immutable campaign is
> archived at https://doi.org/10.5281/zenodo.22150863 (de Dreuzy, 2026). The
> PyAges 1.1 publication archive links that record to the revised software,
> supporting material, and complete rerun reported here. The Ploemeur
> observations are available through the H+ data record (INSU CNRS, 2005), with
> use and redistribution authorized by the data providers. The case map,
> archived outputs, and reproduction commands are documented at
> https://pyage-gw.readthedocs.io/en/stable/science/reproducibility.html.

**Comment**

The proposed paragraph states the GitHub/Zenodo roles only once while retaining
the license, version, tag, commit, CI scope, DOI, publication archive,
Ploemeur-data authorization, and reproduction-documentation link. The factual
release information requested by the reviewers remains tracked; the removal of
duplicate wording is editorial and should not create a new tracked revision.

## Optional broader reductions

These are defensible but should be decided after the high-confidence pass.

### Abstract

**Text before (249 words)**

> Lumped-parameter models (LPMs) infer groundwater transit-time distributions
> by combining environmental-tracer input histories with parameterized age
> distributions. The inferred distributions depend on how tracer inputs are
> specified, which model is selected, and how the forward and inverse problems
> are solved. We present PyAges v1.1, an open-source Python toolkit that supports
> systematic comparisons of these choices and numerical accuracy checks within
> a reproducible workflow. Its modular design separates tracer definitions and
> LPMs from the convolution step, which uses a robust
> CDF–partial-first-moment formulation for continuous distributions. We evaluate
> PyAges across three stages of tracer analysis. For forward modelling, we
> compare simulated concentrations with independent synthetic calculations in
> 270 cases. For inversion, we use 480 paired runs of PyAges and TracerLPM to
> examine parameter recovery and sensitivity to the objective function. For
> Bayesian inference, we use a 19-case benchmark to examine posterior
> correlations and parameter identifiability. In several synthetic inversions,
> mean transit time appears better constrained than the parameters governing
> mixing, dispersion, or shift. In the first of two field applications to
> natural groundwater systems, the posterior median estimates for all 28 age
> fractions at Holten differ from the corresponding published values by less
> than 0.02. At Ploemeur, comparing a restricted sampling window with the full
> record shows how additional observations can narrow the range of plausible
> ages or reveal a persistent model–data mismatch. These tests and field
> applications show how PyAges supports an iterative, reproducible approach to
> testing hypotheses and refining what we can infer about groundwater transit
> times from tracer observations.

**Text after (approximately 180 words)**

> Lumped-parameter models (LPMs) infer groundwater transit-time distributions
> from environmental-tracer input histories and parameterized age
> distributions. Results depend on tracer inputs, model choice, and numerical
> treatment. PyAges v1.1 is an open-source Python toolkit for comparing these
> choices and checking numerical accuracy within a reproducible workflow. Its
> modular design separates tracer and LPM definitions from a robust
> CDF–partial-first-moment convolution for continuous distributions. We
> evaluate PyAges using 270 independent synthetic forward calculations, 480
> paired PyAges–TracerLPM inversions, and a 19-case Bayesian benchmark of
> posterior correlation and identifiability. The synthetic inversions show that
> mean transit time can be better constrained than parameters describing
> mixing, dispersion, or shift. In natural groundwater applications, all 28
> Holten posterior-median age fractions differ from published values by less
> than 0.02. At Ploemeur, the full record narrows the plausible ages or reveals
> a persistent model–data mismatch relative to a restricted sampling window.
> Together, these tests show how PyAges supports reproducible hypothesis testing
> and interpretation of groundwater transit times.

**Comment**

The compact version retains the three evaluation stages and their sizes, the
main identifiability result, the 28 Holten comparisons and 0.02 threshold, and
the Ploemeur finding. It removes detailed transitions and repeated statements
about systematic comparison and reproducibility. Because the abstract has
already been carefully refined and is central to the reviewers' first
impression, this is a medium-risk option. If adopted, reviewer-requested
evidence should remain within the existing tracked insertion; the editorial
compression should not create additional tracked revisions.

### Holten methods

**Text before (132 words)**

> The pumped-water age distribution is represented by fractions in four
> intervals: 0–20, 20–40, 40–60, and >60 years. Responses in the first three
> classes are averaged over 120 uniformly spaced ages. The open-ended class uses
> the published old-water signature: ³H and tritiogenic ³He at 310 years, zero
> ⁸⁵Kr, and 0.45 fraction modern ³⁹Ar. Its fraction therefore represents mixing
> with this end member, not water of exactly 310 years. Three stick-breaking
> variables ensure non-negative fractions summing to one while allowing
> fractions to approach zero or one. Each well uses five chains, extended when
> required by convergence diagnostics. Two slowly mixing wells also use a
> symmetric proposal; details are archived. All seven calibrations satisfy
> split-R-hat < 1.01, with summed autocorrelation-based ESS values of 313–1,373.
> Fig. 3 compares the posterior fractions with Visser et al. (2013).

**Text after (approximately 105 words)**

> The pumped-water age distribution is represented by fractions in four
> intervals: 0–20, 20–40, 40–60, and >60 years. Responses in the first three
> classes are averaged over 120 uniformly spaced ages. The open-ended class uses
> the published old-water signature: ³H and tritiogenic ³He at 310 years, zero
> ⁸⁵Kr, and 0.45 fraction modern ³⁹Ar. Its fraction therefore represents mixing
> with this end member, not water of exactly 310 years. Three stick-breaking
> variables ensure non-negative fractions summing to one. Each well uses five
> chains, extended when required. All seven calibrations satisfy split-R-hat <
> 1.01, with summed autocorrelation-based ESS values of 313–1,373. Fig. 3 compares
> the posterior fractions with Visser et al. (2013).

**Comment**

The age bins, numerical averaging, old-water signature, interpretation of the
open class, compositional constraint, five-chain design, and convergence
results remain. Only the redundant statement that fractions can approach zero
or one and the two-well proposal detail are removed; the latter remains in the
archive. Because these methods support Reviewer 2, Major Comment 3, the retained
scientific information should remain tracked.

### Ploemeur results

**Text before (147 words)**

> At F09, the 2014–2015 window admits older solutions (median *t*₅₀ = 13.3 yr)
> than the full record (4.2 yr), showing that the declining CFC record resolves
> an age ambiguity left by the shorter window. At F11, the corresponding medians
> are 57.4 and 85.4 yr, but the longer record shows that CFC-11 supports the
> full-record interpretation whereas CFC-12 and CFC-113 do not reproduce the
> observed concentration trends under the same model assumptions. The
> additional observations therefore constrain the age interpretation at F09
> and, at F11, identify which tracer records cannot be reconciled within a
> common stationary interpretation. Repeating the calibrations at 10–30%
> relative uncertainty confirms that the main interpretations are robust across
> the tested range (Appendix D2). This example illustrates the flexibility of
> PyAges: data windows, tracer combinations, uncertainty assumptions, and LPMs
> can be changed one at a time and their effects compared within the same tested
> workflow.

**Text after (approximately 115 words)**

> At F09, the 2014–2015 window admits older solutions (median *t*₅₀ = 13.3 yr)
> than the full record (4.2 yr), showing that the declining CFC record resolves
> an age ambiguity left by the shorter window. At F11, the corresponding medians
> are 57.4 and 85.4 yr, but the longer record shows that CFC-11 supports the
> full-record interpretation whereas CFC-12 and CFC-113 do not reproduce the
> observed trends. The additional observations therefore constrain the age
> interpretation at F09 and identify inconsistent tracer records at F11. These
> interpretations remain robust across 10–30% relative uncertainty (Appendix
> D2). By varying one element at a time, the same workflow compares the effects
> of data windows, tracer combinations, uncertainty assumptions, and LPMs.

**Comment**

The revised paragraph preserves both medians at both wells, the different role
of the longer record at F09 and F11, and the 10–30% sensitivity result requested
by Reviewer 1. It removes repeated explanations of the F11 inconsistency and
shortens the final software-use argument. The reviewer-facing conclusions
should stay within their existing tracked insertion.

### Conclusions

**Text before (176 words)**

> PyAges v1.1 infers groundwater TTDs from environmental-tracer observations.
> Continuous LPMs use a CDF–partial-first-moment convolution and discrete masses
> are treated directly. Separate tracer, LPM, and calibration interfaces allow
> an analysis to change while retaining the same forward calculation.
>
> Independent forward benchmarks and the TracerLPM comparison give coherent
> results across the tested families and configurations. Paired L1/L2 and
> uncertainty analyses identify sensitivity to the objective function, error
> scale, and parameter bounds. Holten reproduces a published field
> interpretation, while Ploemeur shows that additional temporal information may
> resolve an age ambiguity or expose inconsistent tracer assumptions. These
> results demonstrate why fit, identifiability, and robustness to assumptions
> must be assessed separately.
>
> Within its stationary-LPM scope, PyAges can compare tracer assumptions, TTDs,
> priors, objective functions, and inverse methods within one validation and
> provenance framework. Users can add LPMs and tracer transformations through
> the documented interfaces, then link the resulting analyses to calibration,
> water-quality, or process-based workflows. The qualified numerical core and
> modular design provide a reproducible basis for testing new formulations and
> for later extensions to transient inference or formal experimental design.

**Text after (approximately 145 words)**

> PyAges v1.1 infers groundwater TTDs from environmental-tracer observations.
> Continuous LPMs use a CDF–partial-first-moment convolution, while discrete
> masses are treated directly. Separate tracer, LPM, and calibration interfaces
> allow assumptions to change without changing the forward calculation.
>
> Independent forward benchmarks and the TracerLPM comparison give coherent
> results across the tested families. Sensitivity analyses show the influence
> of the objective function, error scale, and parameter bounds. Holten
> reproduces a published interpretation, whereas Ploemeur shows how additional
> observations may resolve an age ambiguity or expose inconsistent tracer
> assumptions. Fit, identifiability, and robustness must therefore be assessed
> separately.
>
> Within its stationary-LPM scope, PyAges compares tracer assumptions, TTDs,
> priors, and inverse methods in a reproducible framework. Documented interfaces
> support new LPMs and tracer transformations and link the analyses to
> calibration, water-quality, or process-based workflows. The qualified
> numerical core provides a basis for testing new formulations and later
> extensions to transient inference or experimental design.

**Comment**

This option retains the numerical formulation, modularity, benchmark
conclusions, field results, diagnostic distinction, extension interfaces, and
future scientific scope. It removes repeated references to the same validation
and provenance framework. The conclusion is already concise, so this is lower
priority than the high-confidence cuts. If adopted, existing reviewer-driven
insertions should be shortened in place and purely stylistic changes integrated
without new tracking.

## Passages that should not be cut materially

- The definition of `pptv` and the definitions of TTD, CFCs, SF₆, YAML, and
  DREAM, because Reviewer 1 requested them explicitly.
- The explanation of split-R-hat and ESS, although it can be shortened
  slightly, because Reviewer 1 requested a plain-language explanation and
  citations.
- The SciPy name and the algorithmic descriptions of Powell, Nelder–Mead, and
  L-BFGS-B.
- The 270-case qualification, the targeted discretization evidence, and the
  41-case/12-family analysis in Appendix A, because they answer Reviewer 2’s
  distinction between verification and demonstrated practical value.
- The complete chain accounting and aggregate posterior statistics in Sect.
  3.2, because they answer Reviewer 1’s equifinality question.
- The two-year Holten unsaturated-zone delay and the old-water end-member
  assumptions.
- Table E1’s comparison dimensions and the qualification that no general
  software ranking or direct PyAges–PyTracerLab performance comparison was
  established.

## Recommended implementation order

1. Remove direct duplications: Table 4 cross-reference, Figure 2 case values in
   the main paragraph, Discussion opening, and Appendix E introduction.
2. Compress the end of the Introduction, the Sect. 2 roadmap, and the Sect. 3
   overview.
3. Merge the tracer/LPM extension descriptions while retaining all reviewer
   requirements.
4. Shorten the cross-software and Ploemeur interpretations, keeping their
   numerical evidence and qualifications.
5. Reassess the abstract and conclusion only after the body has been shortened;
   they may then require little or no further change.

This order should remove approximately 400–500 words before any decision on the
optional abstract or field-method reductions.
