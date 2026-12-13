# RC2-M1 proposed response and manuscript additions

Date: 30 November 2026

Status: integrated in r036 and harmonized with tracked revision r039 on
1 December 2026. Revision r039 derives from r038, preserves the PyAges 1.0.2
campaign boundary, and contains no new calibration or MCMC result.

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

## Proposed response to Reviewer 2

Appendix G now compares the documented scope of PyAges 1.0.2, PyTracerLab
0.2.9, and TracerLPM 1.1.0. Table G1 covers their tracer and LPM support,
numerical methods, calibration, extension, reproducibility, and published
verification. We did not run a direct PyAges–PyTracerLab performance test.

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

The case for PyAges rests on the evidence assembled for this study. Its forward
calculation was checked independently in 270 cases and then used in the 480
paired inversions, the sensitivity analyses, and the field examples. The
source, configurations, tests, and numerical outputs are versioned and
archived. PyAges also delegates general numerical operations to SciPy, leaving
its own code to handle tracer and LPM interfaces, convolution, validation, and
run records.

## Proposed Introduction replacement

**Location.** Replace the sentences beginning *PyAges complements these
developments* in the final software-context paragraph of the Introduction.

> PyAges was developed to compare tracer and transit-time hypotheses with the
> same forward calculation. Its catalogue includes classical, shifted, mixed,
> discrete, and shape-free distributions. Continuous LPMs use
> the CDF–partial-first-moment scheme, which avoids resolving narrow densities
> directly within each age interval; discrete masses are treated separately.
> Deterministic calibration and posterior sampling call this same calculation.
> Tracers and LPMs use common interfaces, and each run records its model
> definitions, numerical settings, and provider information. Appendix G
> compares these choices with PyTracerLab and TracerLPM. The numerical
> contribution is a convolution method tested against independent reference
> calculations. The software contribution is that tracers, LPMs, and inference
> methods can be changed without replacing that calculation.

The preceding descriptions of PyTracerLab and TracerLPM can remain factual.
The current general statement that earlier tools are less readily integrated
into automated workflows should either be removed or limited to the specific
interfaces and versions documented in Table G1.

## Proposed Discussion addition

**Location.** Insert after the first paragraph of Sect. 5.3, *Integration into
broader tracer-analysis workflows*.

> PyAges relies on SciPy for generic numerical operations. Its own code is
> concentrated on tracer and LPM interfaces, convolution, validation, and run
> records. This avoids reimplementing standard numerical methods inside the
> package.

> We evaluated the forward calculation in 270 cases covering four classical
> LPM families. We then used the same implementation in 480 paired inversions,
> the L1/L2 comparison, and the Bayesian and field analyses. These tests cover
> the sequence from convolution to posterior reporting, but they do not
> establish a general performance advantage over other software.

This paragraph makes the testing strategy part of the scientific contribution
without repeating the detailed numerical results from Sect. 3.

## Appendix G integrated in r036 and harmonized in r039

### Appendix G Comparison with related tracer LPM software

Table G1 compares the software versions used to define the scope of the
revision: the PyAges 1.0.2 source revision documented for this manuscript,
PyTracerLab 0.2.9, and TracerLPM 1.1.0. Capabilities are reported when they are
documented for the specified version or demonstrated in a published example,
and scientific qualification is reported separately from feature
availability. The table describes different software designs and does not
assign an overall performance score. All calculations and software
capabilities reported in this revision refer to PyAges 1.0.2; the consolidated
software changes will be released as PyAges 1.1 after completion of the review
process.

**Table G1.** Version-specific comparison of PyAges, PyTracerLab, and
TracerLPM. Feature availability and scientific qualification are reported
separately; a listed capability does not imply identical scientific
assumptions, numerical implementation, or evidence across tools.

| Dimension | PyAges 1.0.2 source revision | PyTracerLab 0.2.9 | TracerLPM 1.1.0 |
| --- | --- | --- | --- |
| Primary workflow | Python API, command line, and validated YAML for scripted runs, batches, and controlled variants. | Python package and graphical interface for model construction, calibration, visualization, and report export. | Interactive Excel workbook with worksheets, plots, built-in examples, and Solver-based calibration. |
| Tracer representation | Versioned YAML/CSV tracer definitions and installable data packages, with source and data digests retained in run provenance. | User-supplied input histories with documented decay and production properties, including multi-tracer analyses. | Built-in input histories and treatments for widely used atmospheric and radioactive tracers, including CFCs, SF6, tritium/helium, carbon-14, krypton, and argon. |
| LPM and TTD families | 19 registered definitions in the current source (12 at the frozen campaign tag), spanning discrete, continuous, shifted, mixed, and shape-free forms; external LPMs use the same contracts. | PM, EM, EPM, and DM units, with parallel combinations and source-level extension of model units. | PFM, EMM, EPM, PEM, and DM, together with binary mixtures and user-defined age distributions. |
| Forward calculation | CDF-partial-first-moment integration for continuous LPMs, direct treatment of discrete masses, and a curvature-aware midpoint fallback. | Discrete numerical convolution with internal TTD normalization and documented classical unit formulations. | Time-stepped convolution with analytical formulations for classical LPMs where available. |
| Calibration and uncertainty | Bounded L1/L2 deterministic calibration and single- or multi-chain Metropolis-Hastings sampling through the same forward workflow. | Non-linear least squares, differential evolution, Metropolis-Hastings, and DREAM. | Deterministic error-weighted calibration through Excel Solver. |
| Extension and sensitivity analysis | Installable tracer/LPM packages, validated schemas and checker commands, with provider provenance; configuration variants can isolate one assumption. | Object-oriented extension of units, tracers, and solvers; scripts and the graphical interface support model and scenario variants. | User-defined age distributions and workbook scenarios support alternative models and parameter settings. |
| Software design and methodological traceability | Generic numerical methods are delegated to SciPy. PyAges code covers tracer/LPM interfaces, convolution, validation, and run records; configurations record the selected methods and numerical controls. | Versioned Python package with documented object-oriented model and solver components; methods are identified in the source and documentation. | Versioned Excel workbook with documented calculation and Solver workflows; analysis settings can be retained in the workbook. |
| Reproducibility records | Explicit seeds and controls, versioned schemas, provider/parameter digests, result manifests, and archived case-level evidence. | Versioned open-source package, documented examples, notebooks, random-state controls, and exportable reports. | Versioned workbook, technical documentation, built-in data, and preservable worksheet states. |
| Verification and demonstration | 270 independent forward cases across four classical families; 480 paired PyAges-TracerLPM inversions; L1/L2 and posterior analyses; Holten and Ploemeur applications. | Forward comparison with TracerLPM and solver, scenario, and multi-tracer examples reported in a non-peer-reviewed SSRN preprint; release-specific claims based on package 0.2.9 and its documentation. | Published technical examples and an established reference implementation used in the PyAges and PyTracerLab comparisons. |

All three tools perform tracer convolution with classical LPMs; PyAges and
PyTracerLab also provide Python workflows and Bayesian sampling. In PyAges,
tracers and LPMs share one convolution interface, and each run records its
configuration and providers. Users can change a tracer, LPM, or inference
method without rebuilding the rest of the analysis. SciPy supplies the generic
numerical operations; PyAges implements the domain-specific interfaces,
convolution, validation, and run records. Table G1 reports these concrete
design choices; it does not predict how any of the projects will be maintained.

PyAges' numerical formulation is intended for distributions that are narrow,
shifted, mixed, or partly discrete. For continuous LPMs, the contribution of an
age interval is computed from its probability mass and first moment; discrete
masses are evaluated directly. A midpoint fallback is used when the stored
tracer response is too curved for the linear approximation. The manuscript
makes no general claim about speed. The 270-case qualification covers four
classical LPM families, not the full catalogue.

Available features and supporting evidence are reported separately. The
PyAges forward calculation was checked against independent calculations in 270
cases and then used in the 480 paired inversions, the L1/L2 analysis, and the
Bayesian and field examples. PyTracerLab 0.2.9 is described from its versioned
package and documentation; the cited demonstrations are reported in an SSRN
preprint that had not been peer reviewed at the time of this revision.
TracerLPM 1.1.0 is an official USGS release built around a documented
Excel/Solver workflow. No direct PyAges–PyTracerLab performance comparison was
made. Likewise, the availability of an additional sampler is not taken as
evidence that it is more efficient.

## References and source basis retained in r039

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
- add final page and line references only after the tracked manuscript is
  stabilized.
