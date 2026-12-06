# Shifted-exponential discretization benchmark

This directory implements the numerical qualification exposed by:

```powershell
python -m scripts.qualification.benchmark_shifted_exponential_discretization
```

The benchmark answers a narrow question: when a shifted-exponential transit-
time distribution is narrow or its lower support moves between grid nodes,
how do the production PyAges convolution, independent adaptive quadrature, and
a fixed regular-grid Simpson rule compare in accuracy, regularity, and repeated
evaluation cost?

It does **not** qualify every LPM, tracer, date, or computer. Timing results are
host-specific. The PASS/REVIEW verdict is a regression criterion for this
targeted experiment, not a general scientific ranking of quadrature methods.

## Architecture and data flow

The top-level module is intentionally a small compatibility facade. Existing
imports and the command-line entry point remain stable while implementation
responsibilities are isolated here.

```text
ExperimentConfig
      |
      +--> cases.py --------> accuracy and chronology tables
      |       ^
      |       +------------- numerics.py independent equations
      |
      +--> timing.py -------> timing, convergence, and cost tables
      |                           |
      +---------------------------+
                                  v
                 plotting.py + reporting.py
                                  |
                                  v
                         evidence.py manifest
```

| Module | Responsibility | Must not do |
| --- | --- | --- |
| `config.py` | Immutable protocol, scientific defaults, reduced test protocol, validation | Run experiments or write artifacts |
| `numerics.py` | Independent formulas, adaptive reference, Simpson primitives, immutable numerical containers | Import the production convolution or perform I/O |
| `cases.py` | Affine, CFC-11, and time-curve experiments; regularity aggregation | Render, write files, or time operations |
| `timing.py` | Repeated costs, adaptive tolerance timings, Simpson convergence/cost projection, PyAges hot-path audit | Decide the final verdict or write artifacts |
| `plotting.py` | Publication PDF/PNG figures from completed tables | Recompute numerical results |
| `reporting.py` | French Markdown synthesis from completed tables | Replace full-precision CSV evidence |
| `evidence.py` | Required artifact inventory, hashes, environment and Git provenance | Silently accept an incomplete artifact set |
| `../benchmark_shifted_exponential_discretization.py` | Stable exports, CLI, orchestration, atomic publication | Contain the numerical implementation |

The facade runs stages in dependency order:

1. validate the immutable configuration;
2. run affine and CFC-11 accuracy sweeps and the fixed-LPM chronology;
3. derive regularity diagnostics;
4. measure prepared costs and adaptive tolerance costs;
5. stress Simpson grid phase, derive resolution requirements, and project cost;
6. audit one- and four-tracer PyAges prepared hot paths;
7. join methods at matched requested tolerances;
8. render figures and write `summary.json` and `REPORT.md`;
9. verify the complete artifact inventory and write `manifest.json`;
10. atomically rename the staging directory to the requested output.

If any stage fails, the staging directory is removed. An existing non-empty
output directory is refused so evidence from different runs cannot be mixed.

## Numerical conventions

- Dates, ages, shifts, exponential scales, and grid spacings are in years.
- Concentrations remain in each tracer's native unit (CFC-11 is represented in
  the unit supplied by its registered data).
- The shifted-exponential density is zero below `shift` and is
  `exp(-(age - shift) / mu) / mu` on its support.
- Finite integration windows are not renormalized. Any omitted probability
  mass therefore remains explicit.
- `absolute_error = concentration - reference_concentration`.
- `relative_error = absolute_error / abs(reference_concentration)`, with only
  a machine-tiny lower guard against division by zero.
- First and second residual differences are computed after sorting by shift.
  They diagnose grid aliasing; they are not physical time derivatives.
- Timing preparation is reported separately from repeated proposal evaluation.
  Durations are medians from a monotonic high-resolution wall clock.

### Reference hierarchy

The synthetic affine case uses an exact finite-window formula. The CFC-11
accuracy case uses adaptive Gauss--Kronrod quadrature in the normalized
coordinate `x = (age - shift) / mu`; public tracer chronology knots are passed
as integration breakpoints. The convergence study uses the exact expectation
of the same piecewise-linear tracer response, so its reference does not depend
on the adaptive integrator.

The adaptive tail is cut once the remaining exponential mass reaches
`adaptive_tail_probability`, unless the physical tracer window ends first.
Every adaptive result retains an absolute upper bound on the omitted
concentration contribution.

Regular Simpson grids deliberately remain fixed while `shift` moves. The phase
stress sweep samples multiple sub-cell phases at several physical anchors so a
fortuitous alignment cannot stand in for worst-phase behavior. A requirement
is labelled `tested_bracket` only when the configured resolution ladder
contains a passing grid. Otherwise it is labelled
`first_order_extrapolation`, and the tested failing bound remains in the table.

## Configuration contract

The defaults in `ExperimentConfig` define the scientific run. The table below
documents every field; consult the dataclass for exact default values.

| Fields | Meaning |
| --- | --- |
| `observation_date` | Calendar date of the main CFC-11 response |
| `shift_min`, `shift_max`, `shift_count` | Inclusive shift sweep and its sample count |
| `scales` | Shifted-exponential component means `mu` tested by all main experiments |
| `figure_focus_scale` | Scale highlighted in detailed figures and report tables; must belong to `scales` |
| `regular_intervals` | Positive even interval counts for direct fixed-grid comparisons |
| `simpson_convergence_intervals` | Positive even resolution ladder used by the phase-stress study |
| `simpson_phase_count`, `simpson_anchor_count` | Within-cell phases and physical anchors sampled at each resolution |
| `simpson_cost_probe_intervals` | Large even grid used to measure prepared cost per density ordinate |
| `simpson_cost_probe_shift_count`, `simpson_cost_probe_repeat` | Shifts and wall-clock repetitions used by the large-grid cost probe |
| `simpson_target_relative_errors` | Requested error levels used for resolution and matched-cost tables |
| `affine_upper_age` | Finite upper integration age of the synthetic case |
| `affine_intercept`, `affine_slope` | Coefficients of `response(age) = intercept + slope * age` |
| `adaptive_relative_tolerance`, `adaptive_absolute_tolerance` | SciPy quadrature tolerances for the high-accuracy CFC reference |
| `adaptive_tail_probability` | Maximum exponential mass deliberately discarded from an unbounded tail |
| `timing_shift_count`, `timing_repeat` | Shift samples and median wall-clock repetitions in the general timing sweep |
| `pyages_timing_batch`, `adaptive_timing_batch`, `simpson_timing_batch` | Repeated sweeps per timed call; normalization restores seconds per proposal |
| `pyages_hot_path_evaluation_count`, `pyages_hot_path_repeat` | Proposal count and timing repetitions for the production calibration path |
| `time_curve_date_min`, `time_curve_date_max`, `time_curve_date_count` | Inclusive observation-date chronology and sample count |
| `time_curve_scale`, `time_curve_shift` | Fixed LPM parameters used throughout the chronology |
| `comparison_campaign_proposals` | Proposal population used only for the report's four-tracer workload projection |
| `figure_dpi` | Raster resolution for PNG outputs; PDF remains vector-based |

`ExperimentConfig.quick()` reduces grids, samples, repetitions, and DPI while
preserving all stages and schemas. It is suitable for tests and development
smoke runs only.

## Table contracts

Tables are returned as pandas `DataFrame` objects internally and written as
full-precision CSV by the facade. Column names are part of the evidence
contract.

### Accuracy sweeps

`analytical_sweep.csv` and `cfc11_sweep.csv` share this long-form schema:

| Column | Meaning |
| --- | --- |
| `case` | `affine` or `cfc11_2010` |
| `scale_years`, `shift_years` | LPM parameters |
| `method` | `closed_form`, `adaptive_quadrature`, `pyages_cdf_pfm`, or `simpson_N` |
| `concentration`, `reference_concentration` | Method result and independent reference |
| `absolute_error`, `relative_error` | Signed method-minus-reference errors |

`regularity_summary.csv` groups that schema by case, scale, and method. It adds
sample count, maximum and 95th-percentile absolute error, signed relative-error
range, maximum absolute relative error, residual total variation, maximum
first residual jump, and maximum second residual difference.

### Chronology

`cfc11_time_curve.csv` contains observation date, method, fixed LPM parameters,
concentration, adaptive reference, signed errors, and adaptive evaluation
count. `cfc11_time_curve_summary.csv` records the method sample count,
concentration range, maximum absolute relative error, and maximum absolute
second difference.

### Cost and convergence

| File | Row identity | Principal contents |
| --- | --- | --- |
| `timing_summary.csv` | scale + method | Separate preparation and median repeated cost, work counts, checksums, relative speed, 100/500/1,000-proposal projections |
| `adaptive_tolerance_timings.csv` | scale + requested tolerance | Observed error, adaptive work counts, median cost, checksum |
| `pyages_hot_path_audit.csv` | scale + tracer set | Preparation, shared-cache clone, fixed/varying proposal costs, setter cost, identity checks, history re-evaluation count |
| `simpson_convergence.csv` | scale + tested interval count | Grid spacing, phase sample count, worst and 95th-percentile error |
| `simpson_requirements.csv` | scale + target error | Tested bracket or explicit extrapolation, estimated grid/memory, projected prepared cost |
| `simpson_cost_probe.csv` | scale | Large-grid preparation, batch timing, seconds per proposal and ordinate |
| `same_tolerance_costs.csv` | scale + target error | Joined PyAges, adaptive, and Simpson costs and ratios |

`summary.json` contains the PASS/REVIEW status, headline extrema, focus-scale
requirements and cost ratios, chronology diagnostics, CFC metadata, and the
complete serialized configuration. The targeted PASS rule requires the tested
regular Simpson comparison to expose a maximum CFC relative error above `0.1`
and the PyAges CFC maximum to remain below `2e-4`.

## Publication result summary

The PyAges 1.1 manuscript reports the following rounded results from the
publication evidence. They are interpretive summaries; the full-precision CSV
tables and manifest remain authoritative.

- For a shifted exponential with `mu = 0.1 yr`, the prepared
  CDF--partial-first-moment calculation took about `0.33 ms` per
  tracer-specific convolution. Relative to it, adaptive quadrature took about
  1.7--2.1 times longer, while fixed-grid Simpson took about 6, 70, and 570
  times longer at maximum-error targets near 1%, 0.1%, and 0.01%.
- An illustrative four-chain Metropolis--Hastings workload with 250,000
  proposals per chain gives 1,000,000 forward-model evaluations. With four
  tracers evaluated once per proposal, the corresponding 4,000,000
  tracer-specific convolutions project to about 22 min for the prepared
  CDF--partial-first-moment calculation, 46 min for adaptive quadrature, 26 h
  for fixed-grid Simpson at the 0.1% target, and 8.6 d for fixed-grid Simpson
  at the 0.01% target.
- Across 41 parameter sets from all 12 continuous built-in LPM families, four
  accuracy-matched cases exceeded a tenfold fixed-grid/CDF computation-time
  ratio: gamma with shape 0.5 (about 186), a narrow shifted exponential (82),
  a narrow PEM distribution (41), and a narrow moving uniform distribution
  (23). Three endpoint-singular or broad cases did not reach the 0.1% target
  with 500,000 cells; their ratios of about 107, 97, and 57 are lower bounds,
  not accuracy-matched speedups.
- Narrow inverse-Gaussian and lognormal cases with smooth internal peaks
  reached the 0.1% target with 500 cells and were less expensive with the
  tested prepared grid. Narrowness alone therefore does not imply a benefit.

These timings depend on the implementation, hardware, requested accuracy, and
workload. The workload projection isolates the forward operator and excludes
likelihood evaluation, sampler management, input/output, diagnostics, and
additional sampling dates. The results identify difficult distribution
regimes; they do not establish a universal ranking of integration methods.

## Figures, report, and manifest

`plotting.py` writes every figure as PDF and PNG beneath `figures/`. Composite
figures and their standalone panels intentionally reuse the same method labels,
colors, scales, and source tables. `REPORT.md` is a rounded French synthesis;
CSV files are authoritative when exact values are needed.

`manifest.json` uses schema version 2 and records:

- the complete configuration;
- Git HEAD and concise worktree state;
- Python, platform, NumPy, pandas, SciPy, and Matplotlib versions;
- SHA-256 hashes of the facade, every implementation module, the shared
  publication plotting helper, and available scientific inputs;
- the exact expected artifact list plus SHA-256 hash and byte size for each
  artifact.

The manifest is generated last and is not included in its own digest list.

## Running and checking

Use a new external directory for release evidence:

```powershell
python -m scripts.qualification.benchmark_shifted_exponential_discretization `
  --output C:\pyages-runs\shifted-discretization-qualification
```

For a complete but reduced development run:

```powershell
python -m scripts.qualification.benchmark_shifted_exponential_discretization `
  --quick `
  --output .artifacts\qualification\shifted-discretization-quick
```

The focused automated checks are:

```powershell
python -m pytest -q `
  tests/scripts/qualification/test_benchmark_shifted_exponential_discretization.py
```

The extensive marker adds the full scientific protocol and should be run on a
host intended for qualification:

```powershell
python -m pytest -q --run-extensive `
  tests/scripts/qualification/test_benchmark_shifted_exponential_discretization.py
```

## Extending the benchmark

Keep changes in the module that owns the responsibility:

1. add protocol values to the frozen dataclass and validate their invariants;
2. put independent mathematics in `numerics.py`, without calling the
   production convolution under assessment;
3. return typed tables from `cases.py` or `timing.py` rather than writing files;
4. update consumers and tests together when a table schema changes;
5. add any new final file to `EXPECTED_ARTIFACT_PATHS` so incomplete runs fail;
6. keep orchestration in the facade and preserve atomic publication;
7. document whether new values are measured, analytically derived, or
   extrapolated, and always retain that status in machine-readable evidence.

Do not use the quick protocol to set scientific thresholds, compare machine
performance, or replace a full evidence run.
