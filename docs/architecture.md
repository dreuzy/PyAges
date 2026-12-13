# Architecture

PyAges follows the scientific calculation from inputs to results. Most users
only need the command line and YAML files; contributors can understand the
core through the responsibilities below.

```text
YAML + observations
        |
        v
Concentrations -> CalibrationProblem -> ObjectiveSpec + invert_lpm -> InversionResult
       |                 |
       |                 |-> LikelihoodSpec + PosteriorTarget -> sampler
       |                 |
       |                 |-> CalibrationAlgorithm -> LpmSampleTable
       |                 |            |
       |                 |            `-> MH run (1..N chains) -> diagnostics
       |                 v
       |      Tracer + LPM -> Convolution
       |
       `-> validated observation order and units
```

## Core responsibilities

| Component | Owns | Does not own |
|---|---|---|
| `Concentrations` | A validated observation table | File paths, calibration |
| `Tracer` | Recharge, decay, and production data | Transit-time models |
| `LpmBase` subclasses | Transit-time distributions and parameters | Tracer histories |
| `Convolution` | The forward concentration calculation | Optimization |
| `CalibrationProblem` | Prepared observations, model, convolution, forward prediction, and the legacy chi-square compatibility method | Deterministic objective, likelihood, prior, or search algorithm state |
| `ObjectiveSpec` | Explicit L1 or squared-L2 loss and residual scaling for deterministic inversion | Forward prediction, optimizer state, or posterior likelihood |
| `LikelihoodSpec` | Explicit observation probability-model contract, log likelihood, optional observation contributions, and serializable provenance | Forward prediction, parameter prior, or sampling algorithm |
| `GaussianIndependent` | Known independent Gaussian errors and the historical `-chi_square / 2` target kernel | Deterministic objective selection or parameter prior |
| `PosteriorTarget` | Calibration-range support and composition of forward prediction, likelihood, and prior on a private LPM | Proposals, random numbers, acceptance, or chain storage |
| `invert_lpm()` | Bounded deterministic optimization, multi-start selection, and optimizer provenance | Workflow sample tables or MH/FUQ inference |
| `CalibrationTargetSignature` | Versioned identity of a prepared scientific target | Problem preparation, search state, reporting paths |
| `CalibrationAlgorithm` protocol | In-memory execution and metadata shared structurally by independent algorithms | Implementation reuse, paths, or serialization |
| `MetropolisHastingsRunner` | Common 1..N-chain MH orchestration, optional proposal tuning, diagnostics, qualification status | Workflow paths and serialization |
| `MHRunRecord` | Immutable chain/run configuration, samples, diagnostics, seeds, and target provenance for one run | Workflow paths and file writers |
| `LpmSampleTable` | Calibrated sample rows | Plotting and file-format logic |

Composition is deliberate. Simplex and MH are independent classes implementing
the same structural protocol; neither inherits behavior from the other or from
a calibration base class. Each receives a prepared problem. A convolution
receives a tracer and evaluates an LPM; it is not a tracer subclass.

The public `invert_lpm()` route is deliberately narrower than a workflow
calibration algorithm. It combines the prepared forward problem with an
explicit `ObjectiveSpec` and returns one immutable `InversionResult`; it does
not implement `CalibrationAlgorithm` or produce a posterior sample table.

## Execution flow

A single-date or temporal workflow performs the same common sequence:

1. Require schema 3 at the execution boundary, then validate it with strict
   models. Older layouts and former names are rejected.
2. Resolve every relative path from the configuration file's directory.
3. Load observations with `Concentrations.from_file()`.
4. Build one method-neutral calibration request and prepare one
   `CalibrationProblem` containing the LPM, tracer convolutions, immutable
   tracer grids, and objective function.
5. Clone that prepared template into one fresh mutable problem per selected
   deterministic/Simplex method and per MH stage or chain. Each clone owns its
   LPM and diagnostic state, while the expensive immutable grids and loaded
   tracer histories are reused. Build the versioned
   `CalibrationTargetSignature` and verify that every clone still represents
   the same scientific target.
6. Run deterministic inversion, Simplex/FUQ, and/or the common MH runner
   according to the workflow selection.
7. For MH, initialize the requested chains, optionally run pilots, freeze a common
   proposal covariance, and run production. With at least two chains, diagnose
   them before pooling; with one chain, record that inter-chain diagnostics are
   not applicable.
8. Store each chain in its own `LpmSampleTable.frame`; expose the sole chain as
   the posterior, or create a pooled table only when the multi-chain
   qualification policy permits it.
9. Write standard result tables and audit artifacts, then render optional
   workflow reports from the completed typed method results.

The workflow modules own orchestration only. Their immutable context objects
make resolved paths and runtime options explicit. Cross-domain exports and plot
modules live under the canonical `pyages.reporting` import path, reusable
qualification experiments under `pyages.qualification`, and execution services
under `pyages.workflows.runtime`. Former flat workflow utility imports are
removed before 1.0. Shared configuration-root and result-path rules live in
`pyages.config.paths`; user-derived directory components are validated before
any directory is created.

## Package map

| Package | Purpose |
|---|---|
| `pyages.config` | Strict schema-3 models, loading, and path resolution |
| `pyages.concentrations` | Observation tables and temporal reshaping |
| `pyages.tracer` | Typed tracer configuration and recharge histories |
| `pyages.lpm` | Model registry, transit-time models, and sample analysis |
| `pyages.convolution` | Forward scientific model |
| `pyages.calibration` | Prepared forward problems, deterministic L1/L2 inversion, target signatures, inference methods, priors, parameter grids, and outputs |
| `pyages.workflows` | Public single-date and temporal orchestration, plus runtime services |
| `pyages.reporting` | Reusable result tables and figures |
| `pyages.qualification` | Scientific recovery and benchmark experiments, outside the user API |
| `pyages.data_io` | Validated YAML loading and stable result-file serialization |
| `pyages.cli` | Installed command-line entry point |

Shared scientific data live in `data_core`. Reusable examples live in
`examples`; site-specific studies live in `sites`. Neither directory is a
dependency of the installable `pyages` package.

## Extension points

- Add a tracer through YAML plus an optional `recharge.csv`; core Python code
  normally does not change.
- Add a built-in LPM by implementing the `LpmBase` contract and registering it
  with `@register_lpm` inside PyAges.
- Add an LPM without changing PyAges by subclassing `LpmBase` or `LpmScipy`
  from the stable `pyages.lpm` facade and advertising one `LpmDefinition`
  through the standard `pyages.lpms` package entry-point group. Validate the
  installed package with `pyages check lpm <name>` before using it in a study.
- Add deterministic residual scoring by extending `ObjectiveSpec` and its
  comparison metrics without changing the physical forward model.
- Add an observation probability model by implementing `LikelihoodSpec` and
  selecting it explicitly; an `ObjectiveSpec` is never converted into one.
- Add a calibration algorithm by implementing the structural
  `CalibrationAlgorithm` protocol and returning `LpmSampleTable`.
- Add a workflow by building an explicit context and composing existing core
  objects.

See {doc}`user-guide/adding-tracer` and {doc}`user-guide/adding-lpm` for the
supported procedures.

## Boundaries that must remain stable

Numerical refactoring is protected by analytical, characterization, and golden
tests. Result filenames and `result_manifest.json` form the workflow output
contract. Supported Python imports and the deprecation policy are listed in
{doc}`reference/public-api`.

The maintained diagrams below summarize package dependencies and runtime flow.
The {ref}`developer-run-sequence` adds the complementary UML-style call
sequence from the CLI to result publication. Together these views answer three
different questions: which areas may depend on one another, how scientific data
move through a calculation, and which layer calls the next one.

Exhaustive UML class diagrams are intentionally omitted: they duplicate the API
reference, expose private details, and become stale without improving
understanding of this pipeline-oriented design. Use the generated
{doc}`api/index` for object-level inheritance and signatures. Add a focused
class diagram only when it clarifies a stable public or contributor contract
that cannot be understood from those signatures and the extension procedure.

## Package dependency diagram

```{mermaid}
flowchart TB
  DATA[data_core] --> TRACER[tracer]
  DATA --> LPM[lpm]

  CLI[cli] --> WF[workflows]
  CONFIG[config] --> WF
  CONC[concentrations] --> PROBLEM[CalibrationProblem]
  WF --> CONC
  WF --> PROBLEM

  TRACER --> CONV[convolution]
  LPM --> CONV
  CONV --> PROBLEM
  PROBLEM --> SIGNATURE[CalibrationTargetSignature]
  SIGNATURE --> METHODS
  PROBLEM --> METHODS[calibration methods]
  METHODS --> RESULT[LpmSampleTable]
  RESULT --> IO[data_io]
  RESULT --> REPORTING[reporting tables and plots]

  EXAMPLES[examples and sites] -. configure .-> CLI
  TESTS[tests] -. qualify .-> CONV
  TESTS -. qualify .-> METHODS
```

Arrows represent runtime dependencies or data flow. `examples` and `sites`
consume the installable core; the core does not import them.

This diagram is intentionally conceptual: an arrow can represent either an
import or an object passed at runtime. It is not an exhaustive Python import
graph. The following dependency rules are the ones contributors should enforce:

- `config` validates user intent but does not execute scientific workflows;
- `data_io` owns file formats and immutable serialization schemas, not domain
  calculations;
- scientific packages (`tracer`, `lpm`, `convolution`, and `calibration`) do
  not import workflow or reporting code;
- `workflows` may compose every lower layer, while `reporting` consumes result
  records without controlling execution;
- a new reverse dependency between two top-level packages requires an explicit
  architecture review rather than a convenience import.

`python -m scripts.maintenance.check_architecture` enforces the high-risk
direction automatically: configuration cannot import calibration or the upper
application layers; data and scientific layers cannot import the CLI,
reporting, or workflows; reporting cannot import the CLI or workflows. The
check parses absolute and relative imports, runs in the quick developer profile
and CI, and deliberately leaves the documented bounded domain/data-I/O edges
available.

Public package facades must also remain safe in a fresh interpreter regardless
of import order. The dependency-free sample-count helpers live under
`pyages.config.sampling_schedule`, so the explicit configuration facade does not
need to enter the calibration graph while convolution is initializing. A
subprocess contract test protects a convolution-first import.

Configuration models may validate registered LPM names, while the pure MCMC
schedule calculations they need remain inside `config`. Domain records may use
focused readers or writers from `data_io`; conversely, `data_io` may serialize
those records, but must not acquire scientific behavior. These bounded edges
avoid duplicate validation while keeping execution in the domain and workflow
layers.

## Runtime diagram

```{mermaid}
flowchart TB
  YAML[YAML] --> CFG[Validated config]
  OBSFILE[Observation table] --> OBS[Concentrations]
  CFG --> CTX[WorkflowContext]
  OBS --> TEMPLATE[Prepared CalibrationProblem template]
  CTX --> TEMPLATE
  TEMPLATE --> FACTORY[Fresh-problem factory]
  OBS --> FACTORY[Fresh-problem factory]
  CTX --> FACTORY
  TR[Tracer] --> CONV[Convolution]
  LPM[LPM] --> CONV
  CONV --> TEMPLATE
  FACTORY --> PROBLEM[Per-stage CalibrationProblem]
  PROBLEM --> METHOD[Simplex or one MH chain]
  METHOD --> SAMPLES[LpmSampleTable.frame]
  FACTORY --> INIT[Dispersed starts]
  INIT --> PILOT[Pilot chains]
  PILOT --> COV[Fixed common covariance]
  COV --> CHAINS[Production chains]
  CHAINS --> DIAG[Diagnostics]
  DIAG --> GATE{Qualification policy}
  GATE -->|qualified or explicit exploratory mode| SAMPLES
  GATE -->|required gate fails| AUDIT[Separate chains + audit artifacts]
  SAMPLES --> STATS[Analysis]
  SAMPLES --> FILES[TSV + manifest]
  SAMPLES --> FIGS[Optional figures]
```

The context is named `SingleDateContext` or `TemporalContext` in code; the
generic label above represents their shared role. The same core flow is used
by single-date and temporal workflows. Site code
prepares configuration and observations but does not replace the scientific
components shown here.

The runner receives a problem factory rather than one shared problem because
objective evaluation mutates the LPM state. The workflow prepares the common
scientific target once, then the factory deep-copies its LPM and creates fresh
convolution evaluators for each stage. Only immutable prepared grids and loaded
read-only tracer inputs are shared. Diagnostics remain local to each evaluator,
so this reuse cannot couple chains. Pilot and production random streams are also
separate, while the proposal covariance learned from all pilots is deliberately
common and fixed during production.

## Workflow source layout

The canonical module paths follow responsibilities rather than historical file
growth:

```text
pyages/
  workflows/
    single_date/   calibration adapter, config loader, context, paths, reporting, runner
    temporal/      calibration adapter, cases, context, reporting, runner
    runtime/       shared calibration execution, result lifecycle, plotting session, MH execution
  reporting/
    chronicles.py
    plots/         figures split by output product
  qualification.py  synthetic recovery experiment
sites/ploemeur/workflows/
  ploemeur_workflow.py  study expansion and scheduling
  single_run.py         one site's preparation and reporting around shared MH
```

`runner.py` is deliberately the orchestration entry point in both workflows.
New code imports public workflow entry points from `pyages.workflows`, reporting helpers
from `pyages.reporting`, and the synthetic experiment from
`pyages.qualification`. The former flat workflow utilities and the internal
`pyages.workflows.plots` and `pyages.workflows.synthetic_recovery` paths are
intentionally removed.

### Inheritance policy

Workflow contexts, adapters, and runners use composition; none inherits from a
calibration, reporting, or configuration object. Remaining inheritance has a
current technical role rather than preserving an old execution path:

| Relation | Current role | Why composition is not clearer here |
| --- | --- | --- |
| configuration models → `BaseConfigModel` | applies strict Pydantic validation and rejects unknown fields uniformly | wrapping every model would duplicate validation configuration |
| LPM implementations → `LpmBase` or `LpmScipy` | provides the substitutable model contract used by the registry and convolution | the registry must treat built-in and external models through one interface; `LpmScipy` also implements shared distribution operations |
| domain errors → standard exception classes | lets callers catch one precise failure category | error categorization is the purpose of Python exception inheritance |
| typing interfaces → `Protocol` | checks structural contracts without adding runtime behavior | this is static typing, not inherited implementation |
| `FrozenMapping` → `Mapping` | supplies a real immutable mapping interface | callers need the standard mapping protocol, not a project-specific wrapper API |

Site schemas, including Holten, compose the generic workflow schema instead of
subclassing it. The internal qualification object is named
`SyntheticRecoveryExperiment`; no historical `SyntheticRecoveryWorkflow`
symbol is retained. Compatibility aliases and single-method relay functions
are not used inside workflow execution. MH likewise consumes the common
`PosteriorTarget` directly instead of wrapping it in a method-specific adapter;
the LPM registry exposes one definition resolver rather than a parallel
class-only lookup.

Ploemeur does not own a second MH execution path. Its `single_run.py` builds a
prepared calibration problem and delegates stage paths, managed execution,
serialization, and convergence failure handling to
`pyages.workflows.runtime.mh.execute_mh_run`.
