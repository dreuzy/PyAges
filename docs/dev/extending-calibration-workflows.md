# Extending calibration methods and workflows

PyAges has registries for LPMs and tracer data, but it deliberately has no
automatic registry for calibration methods or workflows. A new method is a
contributor interface that must be selected explicitly by a workflow. A new
workflow must likewise be wired explicitly into the Python facade or CLI if it
is intended to become supported.

This page primarily documents the current contributor contract. Presence in
the selected API reference does not by itself make an object part of the public
compatibility surface defined in {doc}`../reference/public-api`; the
deterministic inversion entry point described below is an explicit exception.

All calibration algorithms are composition-based. For a complete MH example
using fresh problem factories, `MHRunRecord`, and guarded pooling, see
{ref}`multichain-mh-python-contributor-interface`.

## Deterministic inversion is a separate public route

{py:func}`pyages.calibration.invert_lpm` is the supported point-estimation
interface for comparing explicit L1 and squared-L2 objectives. It consumes a
prepared {py:class}`~pyages.calibration.problem.CalibrationProblem`, applies an
{py:class}`~pyages.calibration.objective.ObjectiveSpec`, and returns an
{py:class}`~pyages.calibration.inversion.InversionResult`. It does not implement
the contributor `CalibrationAlgorithm` protocol because it returns one selected
solution rather than an `LpmSampleTable` for workflow reporting.

Keep these extension decisions distinct:

- a new residual scale, loss, or comparison metric belongs in
  `pyages/calibration/objective.py`;
- deterministic optimizer orchestration and provenance belong in
  `pyages/calibration/inversion.py`;
- a new Simplex-, FUQ-, or sampler-like workflow method implements the protocol
  below and retains the workflow result-table contract.

Changing an `ObjectiveSpec` affects only deterministic inversion. It does not
replace the uncertainty-weighted chi-square convention consumed by existing
Simplex or FUQ workflows, and it is never interpreted automatically as the
likelihood consumed by MH.

## Likelihood and posterior-target contracts

`pyages.calibration.likelihood.LikelihoodSpec` is the contributor contract for
an observation probability model. Its method receives observed values, forward
predictions, and prepared observation errors; it returns the normalized total
log likelihood, the proportional-target value, and observation contributions
when the model factorizes that way. `to_dict()` must return detached,
JSON-compatible provenance for the family and its parameterization.

`GaussianIndependent` is currently the only supplied family. Its normalized
log likelihood includes Gaussian constants while its target value is exactly
the historical `-chi_square / 2`. `PosteriorTarget` independently composes one
explicit likelihood with calibration-range support and the existing prior.
Sampling code may consume this target, but likelihood implementations must not
import or depend on an MH sampler. Pass a spec explicitly as
`MetropolisHastings(config, likelihood_spec=...)` for contributor code; omitting
it preserves `GaussianIndependent`. Passing `ObjectiveSpec` is a type error.

For a likelihood evaluated many times against fixed observations, an optional
`prepare(observed, errors)` method may return a callable accepting only modeled
values. Use it solely to retain validated, parameter-independent arrays or
normalization constants; the callable must return exactly the same
`LikelihoodEvaluation` as `evaluate_log_likelihood()`. Likelihoods without this
method remain fully supported through the ordinary checked path.

## Calibration method contract

Do not subclass another calibration algorithm. Implement the structural
{py:class}`pyages.calibration.methods.protocols.CalibrationAlgorithm` contract:

1. set a stable `method` string suitable for an output-directory name;
2. implement `run(problem)` and return a valid
   {py:class}`pyages.lpm.samples.table.LpmSampleTable`;
3. expose resolved settings through `configuration_metadata()`;
4. expose scalar diagnostics through `result_metadata()` and store elapsed
   time in `runtime_seconds`.

This is a typing contract, not a parent class: Python accepts any object with
these operations. Each implementation explicitly receives and validates its
{py:class}`pyages.calibration.problem.CalibrationProblem`. It neither copies
the problem nor acquires hidden state through inheritance.

A returned sample table must preserve these semantics:

| Content | Required contract |
|---|---|
| parameter columns | Every model parameter in `lpm.get_param_names()` order |
| `obj_function` | $\sqrt{\chi^2/n}$, dimensionless; not raw $\chi^2$ |
| concentration columns | Values in `observations.observation_keys()` order and in each tracer's declared unit |
| rows | Joint states; rejected MCMC proposals remain repeated rows when retained |
| derived moments | `mean`, `std`, and quantiles should be added with `add_moments()` before serialization |

Final production chains keep derived moments by default. An MH pilot whose
only consumers are parameter states, acceptance rates, and proposal covariance
may set `MHConfig(derive_moments=False)` to avoid unused post-processing. Such a
pilot table must not be passed to diagnostics or outputs that require the
moment columns.

Use the prepared problem's `objective_function()` so the method cannot silently
replace the forward model or observation-error convention. Calibration ranges
and priors remain the method's responsibility; formula validity stays with the
LPM domain contract.

The smallest useful structural example is:

```python
from time import perf_counter

from pyages.calibration.outputs import write_calibrated_result
from pyages.calibration.objective import normalized_residual_norm
from pyages.lpm.samples import LpmSampleTable


class MyMethod:
    method = "my_method"

    def __init__(self, tolerance: float = 1e-6) -> None:
        self.tolerance = tolerance
        self.evaluations = 0
        self.runtime_seconds = 0.0
        self.problem = None

    def run(self, problem) -> LpmSampleTable:
        problem.ensure_prepared()
        self.problem = problem
        started = perf_counter()
        observed, errors = problem.prepared_observation_arrays()
        lpm = problem.lpm
        assert lpm is not None

        # Replace this initial point with the new search algorithm.
        parameters = lpm.param_init()
        chi_square, modeled = problem.objective_function(
            parameters, observed, errors, return_concentrations=True
        )
        self.evaluations = 1

        results = LpmSampleTable(
            lpm,
            c_names=problem.observations.observation_keys(),
        )
        results.append_sample(
            lpm.p.copy(),
            obj_function=normalized_residual_norm(chi_square, len(observed)),
            concentrations=modeled,
            param_in_bounds=lpm.param_within_calibration_range_array(parameters),
        )
        self.runtime_seconds = perf_counter() - started
        return results.add_moments()

    def configuration_metadata(self) -> dict[str, object]:
        return {"method": self.method, "tolerance": self.tolerance}

    def result_metadata(self) -> dict[str, object]:
        return {"evaluations": self.evaluations}
```

The example evaluates one point only; it demonstrates the interface rather
than a scientifically useful optimizer.

After `results = method.run(problem)`, call
`write_calibrated_result(method, problem, results)` to write the standard tables
documented in {doc}`../reference/outputs`. Output is a separate service, not an
inherited method of the numerical algorithm: it adds the common runtime field,
chooses filenames, and serializes both metadata mappings.

### Method qualification checklist

- reject invalid settings before starting the expensive calculation;
- record all settings, seeds, initialization sources, and proposal metadata;
- make failure explicit when the algorithm does not converge or returns
  non-finite or out-of-calibration-range parameters;
- test the returned joint-sample schema and objective convention;
- test deterministic behavior for fixed seeds;
- add numerical or golden qualification appropriate to the algorithm;
- wire the method once into `run_calibration_methods()`, then map its
  selection, configuration, and result destination in each supporting workflow;
- update the configuration, output, scientific-method, and compatibility pages
  if the method becomes user-facing.

## Workflow contract

A reusable workflow orchestrates existing scientific objects; it does not
inherit from them. Follow the sequence below:

1. validate YAML with a strict Pydantic model (`extra="forbid"`);
2. resolve paths relative to the configuration using the shared loading rules;
3. load observations through `Concentrations.from_file()` or
   `Concentrations.from_dataframe()`;
4. create an isolated run with
   {py:func}`pyages.workflows.runtime.begin_staged_result_run`, then
   place its identity and resolved working/output paths in an explicit,
   preferably immutable context;
5. build a typed calibration request with one scientific target, method
   selection, validated configurations, and a complete `ResultLayout`;
6. call `run_calibration_methods()` so it prepares `CalibrationProblem` once,
   clones it per method or MH stage, runs the selected methods, and writes
   their standard calibration outputs;
7. pass the completed typed method results to workflow-specific reporting for tables
   and optional figures;
8. write {py:func}`pyages.workflows.runtime.write_result_manifest`
   **last**, passing the run identity;
9. call {py:func}`pyages.workflows.runtime.promote_result_run` and
   return the public result path.

The returned `ResultRun` is an opaque lifecycle handle: inspect its identity and
resolved directories as needed, but do not construct or alter it. Pass that same
handle to `promote_result_run()` so the stored compare-and-swap identity remains
bound to the staged tree.

The manifest must index the YAML configuration and every external scientific
input. Its `details` mapping should record the choices needed to understand the
directory tree, such as dataset, mode, LPMs, and case directories. Never write
a `complete` manifest from a `finally` block or after catching and suppressing
an incomplete calculation. Do not bypass staging for a supported public
workflow: direct in-place writers cannot provide the same whole-tree isolation.

Use `pyages.config.paths.result_subdirectory()` for fixed child names, but
validate any user-derived directory component with
`pyages.config.paths.validate_path_component()` before passing it. A public
workflow must have a deterministic, documented layout. Terminal promotion
replaces the preceding tree deliberately; document that lifecycle and require
callers to archive an earlier result when it must be retained.

### Exposure levels

| Intended use | Required integration |
|---|---|
| Repository-only study | Local entry point and README; no import from the installed core |
| Reusable contributor workflow | Module under `pyages.workflows` plus tests; no compatibility promise by default |
| Supported Python workflow | Export through `pyages.workflows.__all__`, add selected API documentation, and update the compatibility policy |
| Installed CLI workflow | Add explicit Click routing, flags, exit behavior, user guide, output contract, and end-to-end tests |

### Workflow qualification checklist

- cover minimal successful execution and every mode with tests;
- verify path resolution inside and outside a source checkout;
- verify the manifest is complete on success, failed for a documented
  scientific gate rejection, and absent for other pre-terminal failures;
- verify every documented artifact name and table schema;
- keep plotting optional and non-interactive for automated runs;
- record random seeds and numerical settings that affect results;
- add a migration note and golden updates for changes that alter scientific
  results.
