# RC2-M1 working comparison — PyAges, PyTracerLab, and TracerLPM

Date: 29 November 2026

Status: detailed evidence note retained in reserve. A shorter, version-specific
comparison was consolidated in Appendix G and Table G1 of tracked revision
r036 and harmonized in r039. This file documents the source analysis behind
that table; it is not the submission-facing response.

## Purpose and reading rule

The table responds to Reviewer 2's request for a structured comparison without
turning the response into a ranking of software. It compares identified
versions and separates a scientific capability from the way it is exposed to
users.

The wording follows four evidence levels:

- **available**: present in the identified software version;
- **documented**: described by the versioned documentation;
- **tested or demonstrated**: exercised by a software test, benchmark, or
  scientific example;
- **not established**: not confirmed by the primary sources consulted.

Absence from a cell means neither that a capability is impossible nor that one
tool is inferior. It means only that the capability was not established for
the named version and interface.

## Versions proposed for the comparison

| Software | Version boundary used in this draft | Primary version evidence |
| --- | --- | --- |
| PyAges | 1.0.2 revision candidate; manuscript campaign boundary `54fc246d2370f7bdc7dadef94ed1a8765c957499` | local source, documentation, tests, and manuscript evidence matrix |
| PyTracerLab | 0.2.9, released 25 March 2026 | PyPI release and attested source commit `143b07af91fc9a150417489d22a490f3433aa15a`; the attached SSRN preprint is used for architecture, limitations, and reported examples |
| TracerLPM | 1.1.0, released 15 January 2020 | USGS software-release page and TracerLPM technical documentation |

The PyAges column excludes the current Unreleased `81Kr`, `36Cl_ideal`, and
generic parent–stable-daughter developments. The study-specific Holten
tritium–tritiogenic-helium calculation may be described only as part of the
frozen manuscript campaign.

The attached PyTracerLab paper is explicitly marked as a preprint that has not
been peer reviewed and does not state a PyTracerLab release number. It can
therefore support the description of the authors' methods, examples, and stated
limitations, but it is not used alone to establish that every described feature
belongs specifically to release 0.2.9. Release-level claims remain tied to the
versioned package and documentation.

## Detailed source comparison retained in reserve

| Dimension | PyAges 1.0.2 revision candidate | PyTracerLab 0.2.9 | TracerLPM 1.1.0 | Interpretation for RC2-M1 |
| --- | --- | --- | --- | --- |
| Intended use | Scriptable framework for formulating, calibrating, and comparing tracer-based TTD hypotheses, including posterior uncertainty and controlled workflow variants. | Python package and graphical application for creating, calibrating, and inspecting environmental-tracer LPMs. | Interactive Excel workbook for fitting and evaluating groundwater-age distributions and related source-response calculations. | PyAges is particularly oriented toward repeatable computational experiments across alternative TTD hypotheses. PyTracerLab gives greater emphasis to combined scripting and graphical interaction, and TracerLPM to spreadsheet accessibility. |
| User interface | Python API, command line, and validated YAML configurations; no graphical interface. Relative paths, overrides, and workflow type are resolved before scientific execution. | Python API plus a dedicated GUI for data loading, model construction, calibration, plotting, and report export. The paper states that the GUI, unlike the package API, is limited to four parallel units, two tracers, and monthly or yearly input resolution. | Excel worksheets, controls, plots, and Solver-based interaction. Built-in tracer histories and workbook examples reduce initial setup for supported cases. | PyAges emphasizes automation and explicit configuration; PyTracerLab emphasizes both scripting and graphical accessibility; TracerLPM emphasizes an interactive spreadsheet workflow. |
| Input validation and units | Observation tables require explicit, internally consistent unit labels for each tracer. Configuration, LPM parameter domains, tracer definitions, and extension metadata are validated before scientific execution; invalid or ambiguous inputs fail at the boundary. | The package harmonizes quantities within a model, but the paper states that consistency of physical units in inputs and parameters remains the user's responsibility. | Expected units and tracer-specific conversions are prescribed by the workbook and documentation. A general schema-validation contract is not established for arbitrary additions. | PyAges offers the most explicit pre-execution input contract documented in the compared sources. This reduces silent configuration drift, but it does not replace scientific review of whether the chosen units and assumptions are appropriate. |
| Tracer representation | Versioned YAML/CSV definitions for distributed tracers, project directories, and installable data-only tracer packages. The frozen 1.0.2 catalogue includes atmospheric, radioactive, and conservative examples; tracer provenance and data digests are recorded. | The user supplies tracer input series. Decay is a global model property; a production switch represents a daughter generated from decay of a supplied parent history. The release documents properties for tritium, tritiogenic helium, carbon-14, krypton-85, and a stable tracer, and the package supports multi-tracer arrays. | Provides built-in histories and treatments for several atmospheric and radioactive tracers, including CFCs, SF6, tritium/helium, carbon-14, krypton, and argon; some analytical preprocessing remains external. | PyAges' documented distinction is external, versioned tracer definitions with provenance. It is not the only tool accepting user-supplied tracer histories or parent–daughter calculations. |
| LPM and TTD representation | Twelve built-in LPM definitions at the campaign boundary, including discrete, continuous, shifted, mixed, and shape-free forms; installable external LPM packages use a versioned entry-point contract and the same parameter schema. | Four documented units—PM, EM, EPM, and DM—can be combined in parallel. Mixing fractions are model properties supplied by the user rather than calibrated parameters and may be varied by scenario. The object-oriented `Unit` interface supports source-level extension. | Five documented single-mixture LPMs—PFM, EMM, EPM, PEM, and DM—plus binary mixtures and user-defined age distributions. | PyAges has the largest named built-in catalogue in the compared version boundaries and applies a common numerical contract to classical, shifted, mixed, discrete, and shape-free structures. Its installable-package interface also adds validation, conflict handling, and provider provenance beyond source-level extension alone. |
| Forward calculation | Integrates linearly interpolated tracer histories using exact LPM mass and partial first moment in each age interval, with separate treatment of discrete masses. The bin contribution is exact when the tracer response is affine; a midpoint contribution is used when the stored midpoint reveals excessive curvature. The submitted operator is qualified against independent reference calculations. | Uses a discrete numerical evaluation of the convolution and internally normalizes the TTD before applying decay. The paper attributes the small differences from TracerLPM in its benchmark to this discrete evaluation, while the documented classical units use analytical expressions for interval mass where available. | Performs time-stepped convolution in the workbook and uses analytical solutions for classical LPM formulations where available. | PyAges' strongest numerical distinction is not a generic claim of exactness: it is one qualified CDF–partial-first-moment formulation designed to retain controlled accuracy across TTDs with very different shapes and resolution requirements. |
| Calibration and uncertainty | Deterministic bounded calibration with explicit L1/L2 and scaling choices, plus single- or multi-chain Metropolis–Hastings posterior sampling using the same forward workflow. | Non-linear least squares, differential evolution, Metropolis–Hastings, and DREAM are documented. The paper's Bayesian examples use bounded uniform priors and Gaussian likelihoods. It states that only one scalar measurement uncertainty per tracer is currently supported, not time-varying uncertainties. | Deterministic, error-weighted calibration through Excel Solver is documented. A Bayesian sampler is not established for the official 1.1.0 workbook. | PyTracerLab offers the broadest solver set. PyAges instead emphasizes comparability: deterministic objectives and posterior sampling reuse the same qualified forward operator, parameter definitions, bounds, and recorded configuration. |
| Controlled sensitivity and reuse | A validated configuration can be copied or overridden to change one tracer, LPM, objective, uncertainty assumption, or numerical control while retaining the remaining workflow. Outputs record the realized configuration and target provenance. | Scripts and the Python API support many model variants. The paper specifically treats uncertain mixing fractions through scenario analysis; the GUI also provides tracer–tracer exploration and editable solver settings. A PyAges-style validated YAML and hashed run-manifest contract is not established. | Workbook inputs and model settings can be varied and workbook copies can preserve scenarios. A machine-readable campaign-manifest contract is not documented in the official release. | All three can support scenarios. PyAges more specifically turns them into controlled, machine-readable variants: the changed assumption, unchanged settings, software provider, and resulting artifacts can be reviewed together. |
| Diagnostics and outputs | Structured parameter, posterior, convergence, prediction, runtime, and provenance outputs; multi-chain diagnostics include rank-normalized split-R-hat and effective sample sizes, with configurable qualification gates. | Posterior samples, convergence information, simulations, editable plots, exported data, and pre-formatted reports are documented. The paper displays joint and marginal DREAM posteriors and uncertainty intervals. | Fitted concentrations, residual/error information, age distributions, and workbook plots are documented; MCMC convergence diagnostics are not applicable to the documented Solver workflow. | PyAges and PyTracerLab both expose posterior diagnostics. PyAges additionally documents terminal status and artifact-level manifest rules. |
| Software design and methodological traceability | Established libraries, notably SciPy, provide generic numerical methods. Package-specific code concentrates on tracer/LPM contracts, convolution, validation, diagnostics, and provenance, with backends and controls recorded. | Versioned Python package with documented object-oriented model and solver components; implemented methods are identified in the source, package documentation, and examples. | Versioned Excel workbook with documented calculation and Solver workflows; the workbook and technical guidance preserve the implemented method and analysis settings. | These are documented design choices, not a prediction of long-term maintenance. PyAges' distinction is the deliberate separation between established numerical backends and traceable domain-specific code. |
| Reproducibility boundary | Versioned YAML schemas, explicit seeds and controls, provider and parameter digests, result manifests, and archived article evidence. External Excel execution remains only partially portable. | Versioned open-source package, examples/notebooks, random-state controls, and exportable reports. A per-run artifact-hash manifest is not established in the consulted release documentation. | Versioned workbook and documentation with built-in data. Reproduction depends on the workbook, Excel/XLL/Solver environment, and preserved worksheet state. The separate PyAges validation runner must not be attributed to TracerLPM itself. | All three provide reproducibility mechanisms, but only PyAges is documented here with a run-level chain from validated configuration to provider/version and parameter digests, terminal manifests, and archived article evidence. |
| Direct evidence relevant to the manuscript | Independent 270-case forward qualification, including grid-refinement checks; 480 paired PyAges–TracerLPM inversions; controlled PyAges L1/L2 analysis; posterior and field-case diagnostics. | The non-peer-reviewed preprint compares PM, EM, EPM, and DM against TracerLPM under three parameter settings each. It also demonstrates parameter recovery with differential evolution and DREAM, a scenario-based mixing analysis, and a three-tracer DREAM example. No new PyAges–PyTracerLab campaign is included in the revision. | Direct counterpart in the submitted 480-case comparison and reference implementation for several examples in the PyTracerLab preprint. | PyAges has the more extensive numerical qualification assembled for this manuscript, notably across model shapes, grid refinement, inverse recovery, and posterior diagnostics. The designs nevertheless answer different questions and must not be pooled into a global score. |

## Evidence added from the attached PyTracerLab preprint

The paper strengthens rather than overturns the proposed positioning:

- PyTracerLab already covers both a scriptable Python workflow and a graphical
  workflow. Interface accessibility, Bayesian inference, multi-tracer analysis,
  and source-level extensibility therefore cannot be claimed as unique PyAges
  capabilities.
- Its four implemented solvers are non-linear least squares, differential
  evolution, Metropolis–Hastings, and DREAM. The article demonstrates
  differential evolution and DREAM in inverse examples; it does not demonstrate
  all four solvers in the same recovery experiment.
- Its forward benchmark comprises four classical LPMs under three parameter
  settings each. This is useful evidence for PyTracerLab, but it is not a direct
  comparison with PyAges and is smaller and differently designed than the
  PyAges qualification and paired inversion campaigns.
- The paper explicitly identifies implementation limits: mixing fractions are
  fixed as model properties and explored by scenarios; only one scalar
  measurement uncertainty per tracer is supported; the GUI is limited to four
  parallel units, two tracers, and monthly or yearly resolution. These are
  scope differences, not grounds for a global quality ranking.
- The article states that consistency of physical units is the user's
  responsibility. This makes PyAges' explicit unit and schema contracts a
  potentially meaningful implementation difference, provided the final
  comparison describes the concrete controls rather than claiming general
  superiority.

## Proposed conclusions for the manuscript

The comparison supports three concise conclusions:

1. PyTracerLab provides a GUI and a broader solver set, while TracerLPM provides
   a mature spreadsheet workflow. PyAges is more specifically designed for
   controlled and repeatable comparison of alternative tracer–TTD hypotheses.
2. PyAges combines the largest named built-in LPM catalogue in the compared
   version boundaries with a qualified CDF–partial-first-moment formulation for
   distributions with contrasting shapes and numerical resolution needs.
3. Its implementation-level contribution is a traceable chain from validated
   configuration and installable tracer/LPM components to calibration,
   diagnostics, manifests, and archived evidence. This makes controlled
   variants of an analysis reviewable without restructuring the scientific
   core.

## Proposed stronger manuscript synthesis

> PyAges is not intended to reproduce the graphical workflow of PyTracerLab or
> the spreadsheet workflow of TracerLPM. It is designed for controlled,
> repeatable experiments across alternative tracer and transit-time hypotheses.
> Its built-in catalogue spans classical, shifted, mixed, discrete, and
> shape-free distributions, evaluated through a common CDF–partial-first-moment
> formulation whose accuracy was qualified across 270 forward cases. The same
> validated configuration and forward operator are then used for deterministic
> calibration and posterior sampling. Tracer and LPM extensions can be installed
> without modifying the scientific core, while provider versions, parameter
> definitions, numerical controls, and output manifests remain associated with
> the run. This emphasis on numerical consistency and traceable variation of an
> analysis complements, rather than duplicates, the broader solver selection of
> PyTracerLab and the interactive accessibility of TracerLPM.

## Points for author discussion

1. Keep the full table in the supplement and summarize only the three
   conclusions above in the main manuscript?
2. Retain the detailed inventory of tracers and LPMs, or replace it with the
   higher-level descriptions used in this draft?
3. Is "user experience" best expressed through the interface row and revised
   Figure 1, rather than claimed as general ease of use?
4. Should the absence of a PyAges GUI be stated explicitly, as in this draft,
   to make the comparison balanced?
5. Should PyAges' external package contracts be presented as a specific
   implementation choice, while acknowledging PyTracerLab's object-oriented
   source-level extension mechanisms?
6. Is the source-based comparison sufficient for the revision, or should a
   small forward-only PyAges–PyTracerLab benchmark be prepared? The present
   evidence provides two comparisons against TracerLPM, not a direct
   PyAges–PyTracerLab test, and must not be presented as one.

## Primary sources consulted

### PyAges

- `docs/science/validation.md`
- `docs/science/reproducibility.md`
- `docs/user-guide/configuration.md`
- `docs/user-guide/external-lpm-models.md`
- `docs/user-guide/adding-tracer.md`
- `docs/reference/outputs.md`
- `docs/reports/external_lpm_extension_audit_2026-11-28.md`
- `article/reports/article_claim_evidence_matrix_1.0.2.md`
- `article/reports/reviewer_reserve/rc2_m1_tracer_boundary_1.0.2.md`

### PyTracerLab 0.2.9

- Rudolph, M. G., Burghardt, D., Hartmann, A., and Wöhling, T., *PyTracerLab:
  An Interactive Tool for Lumped Parameter Modelling of Environmental Tracers*,
  SSRN preprint 7180989, attached author copy. The PDF is marked as not peer
  reviewed and does not identify a package release number.
- [PyPI release and provenance](https://pypi.org/project/PyTracerLab/)
- [User guide and GUI scope](https://igw-tu-dresden.github.io/PyTracerLab/userguide/usage.html)
- [Model units](https://igw-tu-dresden.github.io/PyTracerLab/api/PyTracerLab.model.units.html)
- [Tracer properties](https://igw-tu-dresden.github.io/PyTracerLab/api/PyTracerLab.model.tracers.html)
- [Calibration solvers](https://igw-tu-dresden.github.io/PyTracerLab/api/PyTracerLab.model.solver.html)
- [Development and extension structure](https://igw-tu-dresden.github.io/PyTracerLab/development/devguide.html)
- [Paper example: forward comparison](https://igw-tu-dresden.github.io/PyTracerLab/examples/paper/paper_example_1.html)
- [Paper example: parameter recovery](https://igw-tu-dresden.github.io/PyTracerLab/examples/paper/paper_example_2.html)
- [Paper example: multi-tracer inference](https://igw-tu-dresden.github.io/PyTracerLab/examples/paper/paper_example_5.html)

### TracerLPM 1.1.0

- [USGS software release and version history](https://www.usgs.gov/software/tracerlpm)
- [USGS Techniques and Methods 4-F3](https://pubs.usgs.gov/tm/4-f3/pdf/tm4-F3.pdf)
- [Recent USGS description of the five LPM families](https://pubs.usgs.gov/publication/sir20245127/full)

## Decisions retained in tracked revision r039

- the comparison uses the stated PyAges 1.0.2, PyTracerLab 0.2.9, and
  TracerLPM 1.1.0 version boundaries;
- the compact comparison is placed in Appendix G as Table G1;
- feature availability is separated from scientific qualification;
- the current-source catalogue of 19 LPM definitions is distinguished from
  the 12 definitions used in the frozen article campaign;
- no direct PyAges–PyTracerLab performance comparison is claimed;
- the software-design row reports documented choices without ranking the
  long-term maintainability of the tools;
- final page and line references remain to be added after manuscript
  stabilization.
