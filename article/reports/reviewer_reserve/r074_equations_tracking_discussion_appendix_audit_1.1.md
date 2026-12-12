# R074 audit of equations, tracked changes, Discussion, and appendices

## Scope

This is a read-only audit of
`PyAges_GMD_revision_1.1_tracked_r073_abstract_refinement.docx`. It compares
the current manuscript with the submitted manuscript of 29 August 2026 and
with the reviewer-response draft. It does not modify r073.

The recommended tracking rule is the one already adopted for the revision:

- retain tracked changes for material that directly answers a reviewer;
- integrate editorial rewriting, paragraph merging, shortening, and corrected
  cross-references without creating new tracked changes;
- where a submitted passage has merely been shortened, preserve it as accepted
  text and track only the genuinely new reviewer-facing clause.

## Main decisions

| Question | Decision |
|---|---|
| YAML/Pydantic wording | Replace `mappings` with a direct statement about workflow parameters and configuration files. |
| Pydantic reference | Optional but defensible. Pydantic provides an official software citation. If retained, cite the version in the final locked environment. |
| Last paragraph of Sect. 2.2.3 | The extension contract already existed in the submitted manuscript. Do not track the whole paragraph; track only the genuinely new external-package provenance and duplicate-name checks. |
| Definition of the partial first moment | The equation is present but unnumbered. Keep it unnumbered and remove the expectation/indicator equality, which is not used later. |
| Definition of the normalized RMS metric | Keep it unnumbered unless the text is changed to cite it explicitly as an equation. The current reference to Sect. 2.1.2 is sufficient. |
| Paragraph immediately after Table 3 | Its scientific content was already present in the submitted manuscript. Integrate the current clearer wording without tracking it as a wholly new paragraph. |
| Final paragraph of Sect. 3.1 | Keep tracked: the paired L1/L2 experiment directly answers Reviewer 1, Major Comment 3. Remove the redundant sentence about boundary and local-minimization cases. |
| Discretization evidence | Appendices A3-A4 are present, but the current Sect. 3 introduction no longer states what they demonstrate. Add a tracked result paragraph before Sect. 3.1 rather than at its end, because A2-A4 qualify the forward calculation rather than the cross-software inversion. |
| Discussion structure | Remove the three short subsection headings. Use four connected paragraphs under a single `Discussion` heading. |
| Conclusion structure | Merge the three short paragraphs into one. Paragraph merging itself is editorial and need not be tracked. |
| Appendix A | A1-A2 existed in the submitted manuscript and should not appear wholly new. A3-A4 are new and should remain tracked. |
| Appendix B | The common metrics and parameter mappings existed. Track only the new paired objective-sensitivity analysis and its evidence. |
| Appendix C | Retain it. Its new posterior-shape assessment directly answers Reviewer 1, Major Comment 4, but it can remain compact. |

## 1. Workflow parameters, YAML, and Pydantic

### Current wording

> Workflow configuration files are YAML (YAML Ain’t Markup Language) mappings
> validated before execution with strict Pydantic models.

### Proposed wording

> Workflow parameters are supplied in YAML (YAML Ain’t Markup Language)
> configuration files and validated before execution with strict Pydantic
> models.

This uses both *parameters* and *configuration*, avoids the software-specific
word *mappings*, and states the sequence more directly.

The remainder can stay concise:

> Unknown fields are rejected, expected types and admissible ranges are
> checked, and path and name constraints are validated so malformed
> configurations fail early with explicit errors. Tracer histories and
> observation files retain their documented tabular formats and are checked
> separately when loaded.

### Citation decision

Pydantic now supplies an official `CITATION.cff` and versioned Zenodo records.
The environment audit currently identifies Pydantic 2.13.4, for which the
version DOI is `10.5281/zenodo.20054483`. A suitable entry, if the final locked
environment still uses that version, is:

> Colvin, S., Jolibois, E., Ramezani, H., et al.: Pydantic Validation,
> v2.13.4, Zenodo, https://doi.org/10.5281/zenodo.20054483, 2026.

This citation is not essential to understand the method, because Pydantic is
an implementation dependency rather than a scientific method. It is,
however, good software-paper practice if the library is named in the text and
its validation role is presented as part of the design. Do not cite a version
until the 1.1 environment is frozen.

### Tracking

The YAML/Pydantic paragraph was already present in the submitted manuscript.
Its current whole-paragraph insertion is therefore not justified by a reviewer
request. Integrate the revised wording without tracked changes.

## 2. Last paragraph of Sect. 2.2.3

### Finding

The submitted manuscript already described:

- analytical or vectorized CDFs and partial first moments;
- the numerical fallback when a partial first moment is absent;
- registration through the shared LPM interface;
- unchanged tracer, convolution, and calibration layers;
- vectorization, tests, and implementation guidance.

The current paragraph is shorter and adds a concrete installed-package route,
source recording, and duplicate-name rejection. The whole paragraph should
not therefore appear as a new insertion.

### Recommended text and tracking split

Untracked submitted/reworded basis:

> Built-in continuous LPMs provide analytical or vectorized CDFs and partial
> first moments. If a model supplies no partial first moment, PyAges can
> calculate one numerically, although less efficiently for repeated
> calibration.

Tracked reviewer-facing addition:

> External packages register their LPMs through `pyages.lpms`; PyAges records
> their source and rejects duplicate names.

Untracked submitted/reworded basis:

> A new model therefore needs only its parameterization and distribution
> functions and then uses the standard convolution and calibration workflow.
> Vectorized implementations are recommended, and tests cover normalization,
> moments, CDF-quantile consistency, and convolution behavior; guidance is
> maintained in the archived documentation.

The tracked sentence is justified by Reviewer 1, Major Comment 1, and Reviewer
2, Major Comment 1, which ask for a clearer account of extensibility and the
distinction from related software. The surrounding extension contract is not
new.

## 3. Equation audit

### Recommended numbering rule

Number an equation only when it is cited later by number or when several
subsequent paragraphs depend on it. Leave one-off local definitions
unnumbered. This is already broadly the pattern used in the manuscript and
avoids renumbering Eqs. (6)-(8) and all their cross-references.

| Expression | Current state | Later numerical reference | Recommendation |
|---|---|---|---|
| Convolution | Eq. (1) | Yes | Keep numbered. |
| Tracer production/loss | Eq. (2) | Yes | Keep numbered. |
| Bayes, likelihood, and objective | Eqs. (3)-(5) | Yes | Keep numbered. |
| Normalized RMS, `sqrt(J(theta)/m)` | Displayed, unnumbered | Referred to through Sect. 2.1.2 and described in Fig. 2 | Keep unnumbered. If a later sentence is changed to “Eq. (...)”, then number it and renumber subsequent equations in one controlled pass. |
| Partial first moment, `M(t;theta)` | Displayed, unnumbered | Referred to only as “defined above” | Keep unnumbered. |
| Interval mass, linear response, interval contribution | Eqs. (6)-(8) | Eq. (8) is cited repeatedly | Keep numbered. |
| Synthetic-noise realization in Sect. 3.1 | Displayed, unnumbered | No | Keep unnumbered. |
| Local appendix criteria and residual definitions | Displayed, unnumbered | Only local prose/table use | Keep unnumbered unless a future cross-reference is added. |

### Partial first moment

The equation is not missing from the DOCX: it is present as a Word math object,
but it has no number. The extracted-text placeholder can make it look absent.
The current definition is:

> `M(t;theta) = integral_0^t tau p(tau;theta) d tau =
> E_theta[T 1_{T <= t}]`.

The second equality is mathematically correct, but it introduces the random
variable `T` and indicator notation that are not used elsewhere. The clearer
version is simply:

> `M(t;theta) = integral_0^t tau p(tau;theta) d tau`.

This is an editorial simplification, not a reviewer-requested change, and
should be integrated without tracking.

### Normalized RMS definition

Reviewer 1, Minor Comment 5 asked that the metric be named and defined. The
new explanatory prose should therefore remain tracked. The displayed formula
does not need a number because Fig. 2 already identifies it as the normalized
RMS metric defined in Sect. 2.1.2. Numbering it would add little and would
force a cascade of renumbering.

## 4. Tracking around Table 3 and Sect. 3.1

### Paragraph immediately after Table 3

The submitted manuscript already stated that:

- the tools give the same overall interpretation of recoverability;
- mean transit time is more robust than the second parameter;
- neither tool is uniformly superior;
- different native objectives prevent a simple ranking by residual value.

The current paragraph is a clearer and shorter rendering of that existing
result. It should be accepted as untracked text. This does not hide a reviewer
response: the genuinely new test is in the following paragraph.

### Final paragraph of Sect. 3.1

This paragraph is new and directly answers Reviewer 1, Major Comment 3. It
should remain tracked. The recommended compact wording is:

> To isolate the effect of the objective, all 480 PyAges cases were
> re-optimized with relative L1 and relative L2 while observations, bounds,
> starting points, the Powell optimizer, and numerical settings were held
> fixed (Appendix B). Both branches completed all cases. Relative L2 produced
> the smaller absolute mean-age error in 288 cases, compared with 187 for L1;
> the remaining five cases were tied. Median errors were 1.8 and 2.1 yr. This
> paired difference remained statistically consistent after correction for
> the six comparisons (Holm-adjusted *p* = 2.7 × 10⁻⁶). Recovery of the second
> parameter did not differ clearly between the objectives. Matching
> TracerLPM's relative-L1 objective reduced the median absolute
> between-software age difference from 0.51 to 0.32 yr, but did not improve
> recovery of the generating parameters. Objective choice therefore explains
> part of the typical difference between the tools, but neither objective nor
> software is uniformly better.

Delete:

> Boundary solutions and the six local-minimization cases are also reported
> there.

The first sentence already points to Appendix B, where those qualifications
belong. Removing the final sentence loses no scientific evidence.

## 5. Missing bridge to the discretization tests

### Finding

The discretization work is present in Appendices A3-A4 and in the
reproducibility documentation. However, the current opening of Sect. 3 lists
the independent forward calculation, paired inversions, and Bayesian
benchmark without mentioning the new practical-value analysis. This is now a
coherence gap: the response letter states that Sect. 3 distinguishes
verification from the targeted regularity and repeated-evaluation tests, but
r073 does not make that distinction explicitly.

### Proposed tracked opening of Sect. 3

> The assessment moves from the forward calculation to complete inference.
> Independent calculations first test numerical accuracy and regularity. Paired
> PyAges-TracerLPM inversions and an L1/L2 analysis then test parameter recovery
> and objective sensitivity; a separate Bayesian benchmark examines posterior
> correlation and identifiability.
>
> All 270 forward cases passed the independent accuracy criteria (Appendix A2).
> Further stress tests show that the CDF-partial-first-moment formulation remains
> accurate when narrow or shifted distributions move relative to a fixed grid
> and when endpoint singularities make pointwise density integration converge
> slowly (Appendices A3-A4). In these difficult regimes, it avoids severe and
> irregular grid refinement during repeated evaluations. Smooth distributions
> can instead be evaluated efficiently on a prepared grid, so these results
> demonstrate robustness across contrasting LPM shapes rather than a universal
> speed advantage.

This paragraph belongs before Sect. 3.1, not at its end: Sect. 3.1 is the
PyAges-TracerLPM inverse benchmark, whereas A2-A4 concern the forward operator.
The result paragraph should remain tracked because it directly answers Reviewer
2, Major Comment 2 and fixes the currently unsupported claim in the response
letter.

## 6. Discussion: recommended structure without subsections

### Structural decision

The three current subsection headings introduce sections of only two, three,
and four short paragraphs. They fragment the argument more than they help it.
The reviewer responses can still point to “the Discussion” rather than to
subsection numbers. The clearest structure is a single `Discussion` heading
followed by four connected paragraphs:

1. numerical robustness and software design;
2. fit, convergence, identifiability, and structural adequacy;
3. standalone use and integration into broader hydrogeological workflows;
4. scope and future scientific extensions.

Removing the subsection headings and merging paragraphs are editorial actions
and should not create new tracked changes. The substantive reviewer-requested
claims inside the paragraphs remain tracked.

### Proposed Discussion text

> The results highlight three related aspects of tracer-based LPM inference:
> the numerical stability needed to compare alternative model structures, the
> distinction between fit and identifiability, and the place of the workflow
> within broader hydrogeological analyses. Repeated calibration requires a
> convolution method that remains stable as an optimizer or sampler explores
> distributions with contrasting shapes, narrow components, moving support
> limits, or endpoint singularities. The CDF-partial-first-moment formulation
> provides a common treatment for continuous LPMs, while discrete masses are
> evaluated directly. Appendices A3-A4 show that its benefit is largest where
> a fixed grid must be extremely fine, whereas smooth internal peaks may be
> cheaper on a prepared grid; the contribution is therefore robustness across
> the declared parameter domain rather than a universal speed advantage.
> PyAges combines this operator with separate tracer, LPM, and inverse
> interfaces and delegates general numerical operations to established NumPy
> and SciPy routines. Models and calibration assumptions can therefore be
> changed without introducing a different forward implementation, although
> each new tracer transformation or LPM still requires scientific validation.
>
> Across the synthetic and field experiments, fit, chain convergence,
> parameter identifiability, and structural adequacy provide different
> information. In the shifted-exponential benchmark, *mu* and *t0* compensate
> along a strongly correlated posterior ridge although MTT is much better
> constrained; joint posterior sampling reveals this behavior beyond a single
> optimum. At Holten, the published age fractions are recovered and the tested
> prior change has little effect, but the result remains conditional on the
> four-bin representation and tracer assumptions. At Ploemeur, the longer
> record constrains the age interpretation at F09 but exposes inconsistent
> tracer trends at F11. These experiments show which conclusions persist when
> one assumption is changed; they do not establish that a selected LPM is
> uniquely correct (Green et al., 2014; Marçais et al., 2015; Massoudieh et
> al., 2014a; Knowling et al., 2020).
>
> PyAges can be used as a complete tracer-inference tool or as a component of
> a larger Python workflow for calibration, water-quality analysis, or
> process-model testing. Tracer-based LPM inference and distributed
> groundwater modeling are complementary: environmental tracers can constrain
> process-based models, while flow models can suggest plausible transit-time
> structures and parameter ranges (Sanford, 2011; Leray et al., 2019; Gauvain
> et al., 2021). An inferred TTD can also be reused as a temporal transfer
> function for other recharge or solute-input histories when the corresponding
> transport and reaction assumptions are made explicit (Eberts et al., 2012;
> Jurgens et al., 2016; Alikhani et al., 2016).
>
> The present scope is stationary LPM inference under explicit tracer,
> transport, and error assumptions. Long multi-tracer time series may instead
> motivate transient formulations such as StorAge Selection functions, which
> require observations capable of constraining additional temporal degrees of
> freedom (Botter et al., 2011; Rinaldo et al., 2015; Massoudieh, 2013; Harman
> and Xu Fei, 2024; Türk et al., 2026; Jurgens and Levy, 2026). Formal
> data-worth methods are not part of PyAges 1.1, and developing a new LPM for a
> specific process remains a separate scientific study. PyAges provides a
> tested and reproducible setting for such work by recording the code, inputs,
> settings, random seeds, and post-processing that define each experiment
> (Hutton et al., 2016).

This version states the general message before the individual examples,
connects numerical robustness to the range of distributions explored during
optimization and MCMC, retains the use of established libraries, and makes
standalone and embedded use explicit.

## 7. Conclusion as one paragraph

Paragraph breaks can be removed without tracking. The following text keeps
the contribution, validation evidence, natural cases, limitation, and outlook
in one paragraph:

> PyAges v1.1 provides a reproducible framework for inferring groundwater
> transit-time distributions from environmental-tracer observations. Its
> CDF-partial-first-moment formulation applies a common forward calculation to
> contrasting continuous distributions, while discrete masses are evaluated
> directly; separate tracer, LPM, and calibration interfaces allow assumptions
> to be varied without rebuilding the analysis. Independent synthetic
> calculations validate the forward implementation within the tested families
> and parameter regimes, and the paired TracerLPM, L1/L2, and Bayesian
> experiments test parameter recovery, objective sensitivity, and
> identifiability. The Holten and Ploemeur cases illustrate the same workflow
> on natural systems by reproducing a published age interpretation, exploiting
> repeated observations, and identifying inconsistent tracer behavior. PyAges
> can therefore be used on its own or within broader calibration,
> water-quality, and process-modeling workflows, while its tested numerical
> core and documented interfaces provide a basis for evaluating new tracer
> representations, LPMs, and future transient or experimental-design
> extensions.

The word *validate* is scoped to the tested families and parameter regimes; it
does not claim universal validation of every tracer, LPM, or hydrogeological
setting.

## 8. Systematic appendix audit

### Origin and tracking status

| Current appendix | Present in submitted manuscript? | Main change in the revision | Recommended tracking |
|---|---:|---|---|
| A1. Adaptive discretization | Yes | Strongly shortened and clarified | Accept as untracked editorial compression. |
| A2. Independent verification | Yes | Strongly shortened and given a clearer local conclusion | Accept the existing verification as untracked; track only any new sentence explicitly distinguishing verification from demonstrated benefit. |
| A3. Narrow shifted distributions | No | New targeted numerical-regime and cost analysis | Keep tracked in full. |
| A4. Continuous LPM regimes | No | New 41-case, 12-family analysis and counterexamples | Keep tracked in full. |
| B. Common metrics and objective sensitivity | Yes, as common metrics and mappings | Added paired L1/L2 analysis, Table B1, Fig. B1, bounds and local-minimization evidence | Accept common metrics/mappings as untracked; keep the new sensitivity material tracked. |
| C. Posterior dependence and shape | Yes, as detailed posterior tables | Replaced repeated tables with an exploratory correlation/mode screen and Table C1 | Keep the new shape assessment tracked because it directly answers Reviewer 1, Major Comment 4. |
| D. Field robustness | Yes, as Holten prior sensitivity | Condensed Holten material and added Ploemeur uncertainty sensitivity | Accept D1 as untracked; keep D2 tracked. |
| E. Related-software comparison | No; the submitted Appendix E was reproducibility logistics | New structured software comparison | Keep the new Appendix E tracked in full. |

### Appendix A3: safe compression

A3 should remain because it provides the concrete accuracy and cost evidence
requested by Reviewer 2. It can be reduced from five prose paragraphs to
three without losing the result:

1. combine the test design and independent-reference description;
2. retain the fixed-grid errors and Fig. A1 conclusion;
3. combine the per-convolution timings and illustrative MCMC projection, with
   the hardware and scope qualification.

The MCMC projection should not be removed: it translates sub-millisecond
differences into the repeated-evaluation scale specifically requested by the
reviewer.

### Appendix A4: safe compression

A4 can be reduced from three paragraphs to two:

1. design, 41 cases, 12 families, 0.1% target, four accuracy-matched gains, and
   three lower-bound cases;
2. interpretation of moving support limits and endpoint singularities, plus
   the inverse-Gaussian and lognormal counterexamples and the explicit
   statement that the advantage is not universal.

Both A3 and A4 must be cited from Sect. 3. Their new status and the reviewer
request justify tracked changes.

### Appendix B

Appendix B remains necessary because the main text should not carry common
metric equations, parameter mappings, boundary counts, or optimizer
exceptions. The current tracking is too broad. The metric definitions and
parameter mappings were present in the submitted Appendix B and should be
accepted as untracked text. The paired L1/L2 design, Table B1, Fig. B1, and its
conclusion are new and should remain tracked.

The appendix can be shortened by deleting the sentence that Table 3 is not
repeated and by combining the boundary/local-minimization paragraph with the
short conclusion. Do not remove the case counts from the appendix; they are
the audit trail for the qualified main-text conclusion.

### Appendix C

Appendix C is still necessary. Reviewer 1 explicitly asked whether the
equifinality could include broad, correlated, or multimodal posteriors. The
main text gives the scientific conclusion; Appendix C records how apparent
secondary features were screened and gives the 19-case evidence in Table C1.

It is already compact. A minimal further reduction is possible:

> Appendix C examines whether the *mu*-*t0* trade-off forms a continuous ridge
> or stable separated modes. Pooled and chain-specific marginal distributions
> were compared across several kernel-smoothing levels, together with the
> joint posterior structure. This is an exploratory screen rather than a
> formal test of unimodality; complete settings and diagnostic figures are
> retained in the archive. Table C1 reports the pooled results.

Retain the final qualified conclusion that cases 2, 5, and 8 contain only
smoothing-sensitive shoulders and that unimodality has not been proven.

## 9. Recommended next Word revision

If these decisions are approved, the next DOCX should be produced from r073 in
this order:

1. integrate the YAML/Pydantic wording and the shortened partial-first-moment
   definition without tracking;
2. rebalance tracking in Sect. 2.2.3 and after Table 3;
3. add the tracked Sect. 3 bridge to Appendices A3-A4;
4. shorten the tracked L1/L2 paragraph and remove its final redundant sentence;
5. restructure the Discussion without subsection headings, preserving tracked
   reviewer-facing claims but not tracking paragraph mechanics;
6. merge the Conclusion into one paragraph;
7. accept A1-A2 and the pre-existing part of B as untracked, while preserving
   reviewer-driven tracking in A3-A4, the new part of B, C, D2, and E;
8. update the reviewer-response wording only where the new structure changes a
   section or appendix pointer;
9. render and inspect every page, then rerun the revision, equation,
   cross-reference, and appendix-call audits.
