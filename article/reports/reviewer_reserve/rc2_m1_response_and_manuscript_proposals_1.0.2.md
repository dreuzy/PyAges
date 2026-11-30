# RC2-M1 proposed response and manuscript additions

Date: 30 November 2026

Status: integrated in tracked revision r027 on 30 November 2026. Revision r027
derives from r026 and preserves the PyAges 1.0.2 campaign boundary.

## Recommended placement

The comparison should remain concise in the main manuscript and be developed
in a new Appendix G:

1. replace the final PyAges-positioning sentences in the Introduction with one
   focused paragraph;
2. add one paragraph on testing and qualification in Sect. 5.3, *Integration
   into broader tracer-analysis workflows*;
3. add Appendix G after the current Appendix F, so the Ploemeur uncertainty
   appendix and its cross-references remain unchanged;
4. place the versioned software comparison in Table G1 and follow it with a
   short interpretation of the practical differences.

No additional conclusion paragraph is recommended. The current conclusion
already identifies the numerically characterized operator, the benchmarks,
the uncertainty analysis, and the reproducibility archive; another summary
would repeat rather than strengthen that message.

This revision requires no new calibration, MCMC chain, or change to the
canonical campaign.

## Reviewer concern addressed

Reviewer 2 asks for a systematic comparison with closely related tools,
especially PyTracerLab and TracerLPM, covering tracer and LPM support,
numerical methods, calibration and uncertainty analysis, extensibility, and
reproducibility. The reviewer also asks that the practical value of PyAges be
supported by evidence rather than inferred from a feature list. The official
comment is available at
<https://doi.org/10.5194/egusphere-2026-5201-RC2>.

The complete reviewer wording should be copied from the official comment into
the final response letter. The response below begins directly with the action
taken and does not use a formulaic acknowledgement.

## Proposed response to Reviewer 2

We have added a version-specific comparison of PyAges, PyTracerLab, and
TracerLPM in Appendix G and summarized its implications in the Introduction
and Discussion. Table G1 covers tracer representation, LPM families, forward
calculation, calibration and uncertainty analysis, interfaces, extensibility,
reproducibility, and the verification evidence available for each tool. The
comparison describes the intended workflow of each software package rather
than assigning a general rank.

The revised manuscript now states the PyAges contribution more directly.
PyAges evaluates classical, shifted, mixed, discrete, and shape-free LPMs
through a common CDF-partial-first-moment framework. The same forward operator
is used for deterministic calibration and Metropolis-Hastings sampling. API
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
direct PyAges-PyTracerLab performance comparison.

## Proposed Introduction replacement

**Location.** Replace the sentences beginning *PyAges complements these
developments* in the final software-context paragraph of the Introduction.

> PyAges complements these developments by focusing on a tested computational
> workflow for comparing tracer and transit-time hypotheses. Its built-in
> catalogue spans classical, shifted, mixed, discrete, and shape-free
> distributions. The CDF-partial-first-moment formulation evaluates interval
> contributions from the LPM probability mass and first moment, without
> requiring a narrow density to be resolved directly within each age interval.
> The same forward operator is used for deterministic calibration and posterior
> sampling, while versioned configurations and extension contracts keep model
> definitions, numerical controls, and provider provenance associated with the
> run. Appendix G compares this scope with PyTracerLab and TracerLPM. The
> contribution of PyAges lies in this combination of numerical formulation,
> qualification, and traceable reuse rather than in a new Bayesian algorithm or
> LPM family.

The preceding descriptions of PyTracerLab and TracerLPM can remain factual.
The current general statement that earlier tools are less readily integrated
into automated workflows should either be removed or limited to the specific
interfaces and versions documented in Table G1.

## Proposed Discussion addition

**Location.** Insert after the first paragraph of Sect. 5.3, *Integration into
broader tracer-analysis workflows*.

> The practical contribution of PyAges also depends on how far the workflow has
> been exercised. The forward operator was evaluated against independent
> calculations in 270 cases spanning four classical LPM families, with grid
> refinement used to characterize numerical discrepancies. The inverse
> workflow was then tested in 480 paired synthetic cases against TracerLPM and
> in a controlled comparison of L1 and L2 objectives. The Bayesian and field
> applications add prespecified multi-chain diagnostics and case-level archived
> outputs. Together, these tests qualify the sequence from convolution to
> calibration and posterior reporting that is exposed to users. They support
> the reliability of the implemented workflow without implying that PyAges
> should outperform other software for every model or application.

This paragraph makes the testing strategy part of the scientific contribution
without repeating the detailed numerical results from Sect. 3.

## Appendix G integrated in r027

### Appendix G Comparison with related tracer LPM software

Table G1 compares the software versions used to define the scope of the
revision: the PyAges 1.0.2 manuscript boundary, PyTracerLab 0.2.9, and
TracerLPM 1.1.0. Capabilities are reported when they are documented for the
specified version or demonstrated in a published example. The table describes
different software designs and does not assign an overall performance score.
Unreleased PyAges developments are excluded.

**Table G1.** Version-specific comparison of PyAges, PyTracerLab, and
TracerLPM. The evidence combines versioned software documentation, published
examples, and the qualification results reported in this manuscript. A listed
capability does not imply identical scientific assumptions or numerical
implementation across tools.

| Dimension | PyAges 1.0.2 manuscript boundary | PyTracerLab 0.2.9 | TracerLPM 1.1.0 |
| --- | --- | --- | --- |
| Primary workflow | Python API, command line, and validated YAML configurations for scripted single runs, batches, and controlled variants. | Python package and graphical interface for model construction, calibration, visualization, and report export. | Interactive Excel workbook with worksheets, plots, built-in examples, and Solver-based calibration. |
| Tracer representation | Versioned YAML/CSV definitions, project data directories, and installable data-only tracer packages. The 1.0.2 catalogue includes atmospheric, radioactive, and conservative tracers, with source and data digests retained in provenance. | User-supplied input histories with documented decay and production properties, including multi-tracer analyses. | Built-in input histories and treatments for widely used atmospheric and radioactive tracers, including CFCs, SF6, tritium/helium, carbon-14, krypton, and argon. |
| LPM and TTD families | Twelve named built-in definitions at the campaign boundary, including discrete, continuous, shifted, mixed, and shape-free forms. External LPM packages use the same parameter and provenance contracts. | PM, EM, EPM, and DM units, with parallel combinations and object-oriented extension of model units. | PFM, EMM, EPM, PEM, and DM, together with binary mixtures and user-defined age distributions. |
| Forward calculation | Product integration based on the LPM CDF and partial first moment, with direct evaluation of discrete masses and a curvature-aware midpoint fallback. | Discrete numerical convolution with internal TTD normalization and classical unit formulations. | Time-stepped convolution with analytical formulations for classical LPMs where available. |
| Calibration and uncertainty | Bounded deterministic calibration with explicit L1/L2 and scaling choices; single- or multi-chain Metropolis-Hastings sampling through the same forward workflow. | Non-linear least squares, differential evolution, Metropolis-Hastings, and DREAM. | Deterministic error-weighted calibration through Excel Solver. |
| Extension and sensitivity analysis | Installable tracer and LPM packages, validated parameter schemas, checker commands, conflict handling, and provider provenance. Configuration variants can change one assumption while retaining the remaining workflow. | Object-oriented extension of units, tracers, and solvers; scripts and the graphical interface support model and scenario variants. | User-defined age distributions and workbook scenarios support alternative models and parameter settings. |
| Reproducibility records | Explicit seeds and controls, versioned schemas, provider and parameter digests, terminal result manifests, and archived case-level evidence. | Versioned open-source package, documented examples, notebooks, random-state controls, and exportable reports. | Versioned workbook, technical documentation, built-in data, and preservable worksheet states. |
| Verification and demonstration | Independent 270-case forward qualification with grid-refinement checks; 480 paired PyAges-TracerLPM inversions; controlled L1/L2 analysis; posterior diagnostics and two field applications. | Forward comparison with TracerLPM for four LPMs and three parameter settings; synthetic differential-evolution and DREAM examples; scenario and multi-tracer demonstrations. | Published technical examples and an established reference implementation used in both the PyAges and PyTracerLab comparisons. |

The three tools overlap in their support for tracer convolution and classical
LPM analysis, and both PyAges and PyTracerLab provide Python and Bayesian
workflows. PyAges is distinguished here by the combination of a broader named
built-in LPM catalogue, one CDF-partial-first-moment contract for continuous
models, direct handling of discrete masses, installable extension contracts,
and run-level provenance. This combination is useful when the same analysis
must be repeated across alternative TTD structures, tracer definitions,
objectives, priors, or numerical controls.

The numerical formulation is most relevant when a distribution is narrow,
shifted, mixed, or otherwise difficult to represent through direct sampling of
its density on a common grid. For an affine tracer response within an age
interval, PyAges computes the contribution from the exact interval probability
mass and first-moment increment. A midpoint contribution is used when the
stored response reveals excessive curvature, and discrete masses are evaluated
directly. The manuscript does not claim a general speed advantage; the benefit
established here is a common, qualified calculation across contrasting model
structures.

The qualification evidence also addresses a different question from the
feature comparison. The 270 forward cases test the numerical operator against
independent calculations, while the 480 paired inversions test parameter
recovery in a controlled cross-software setting. The L1/L2 analysis then
isolates the influence of the objective function, and the multi-chain
applications test posterior sampling and reporting. The PyTracerLab examples
provide separate evidence for that software. Because no direct
PyAges-PyTracerLab performance experiment was conducted, Table G1 does not
infer one from their respective comparisons with TracerLPM.

## References already available in r026

- Jurgens et al. (2012), TracerLPM technical documentation;
- Rudolph et al. (2026), PyTracerLab SSRN preprint;
- the PyAges numerical-verification, cross-software, and reproducibility
  sections already cited in the manuscript.

The final Appendix G should additionally cite the versioned PyTracerLab and
TracerLPM software pages in the caption or accompanying text if journal style
permits software-version URLs there.

## Remaining checks before submission

- verify the final table against the exact archived software artifacts and
  retain cautious wording where a capability is not established;
- insert the complete official reviewer wording in the response letter;
- add final page and line references only after the tracked manuscript is
  stabilized.
