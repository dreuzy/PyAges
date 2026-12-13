# Configuration Reference

PyAges uses YAML configuration files to control workflows. This reference
documents all available options.

All user-facing configuration models are strict: an unknown section or field
is rejected rather than ignored. Type errors and violated numeric bounds are
reported before the scientific workflow starts.

PyAges 1.1.0rc3 uses configuration schema 3. It uses common section names in
both workflows and always resolves relative paths from the YAML file's
directory. Generate a complete example with:

```bash
pyages new config quickstart
```

A schema-3 file starts with an explicit discriminator and uses the following
canonical sections:

```yaml
schema_version: 3
workflow:
  kind: single_date
data: {}
lpm:
  models: [exp_shifted]
calibration:
  metropolis_hastings: {}
output: {}
```

The configuration schema number is independent of both the PyAges package
version (`1.1.0rc3`) and the result-manifest schema; it versions only YAML syntax.
All maintained workflow files under `examples/` use schema 3 and are current
starting points. Older layouts and former field names are no longer part of
PyAges: there is no implicit conversion and no compatibility alias. To update
an old study, generate a fresh schema-3 file, then copy and review its scientific
values field by field. Runtime loading rejects unknown sections instead of
guessing what they mean.

For the complete section and field mappings, path rules, random-seed changes,
and Python API replacements, follow {doc}`configuration-compatibility`.

## Single-date workflow configuration

Used with `pyages run <config.yaml>`.

### Workflow Section

```yaml
workflow:
  kind: single_date
```

`kind` is required. It is the sole workflow discriminator used by the CLI.

### Data Section

```yaml
data:
  name: ploemeur_F09_2010.txt       # Input data filename
  label: Ploemeur F09               # Optional display label
  year: 2010                        # Reference year for labels/metadata
  data_dir: examples/natural/ploemeur/data  # Observation directory
  verbose: true                     # Print diagnostics
  missing_error_rel: 0.01           # Fill zero errors from uniform tracer scales
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | No | Portable input filename as one path component (no separator, drive prefix, `.` or `..`); placeholder default `example_dataset` |
| `label` | string or null | No | Optional display label; default `null` |
| `year` | integer | No | Reference year for metadata; default `2010` |
| `data_dir` | path | No | Observation directory; placeholder default `examples/data` |
| `verbose` | boolean | No | Enable verbose output; default `true` |
| `missing_error_rel` | number | No | Fraction in `(0, 1)` of the uniform tracer-response scale used only to replace zero input errors; default `0.01` |

The effective errors are written to `concentrations.txt`. The result manifest
also records `missing_error_rel` and every row changed by this policy; no
imputation occurs inside an optimization or MCMC loop.

**Tracer selection rule:** the `element` column in your data file determines
which tracers are used. Each element must match a tracer folder under
`data_core/data_tracer/` (or a site-specific tracer directory).

### LPM Section

```yaml
lpm:
  models: [dirac_double]            # Exactly one LPM for this workflow
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `models` | one-item array | No | One LPM identifier as a path component; default `[dirac_double]` |
| `directory` | path | No | Optional directory containing `<model>/params.yaml`; when omitted, PyAges uses the data packaged with the installed distribution |

Omitting `directory` is the portable choice for standard LPMs: the same file
then works in a source checkout and after wheel installation. Set it only for
custom parameter files. A relative override is resolved beside the YAML file,
so `directory: custom_lpm` means a `custom_lpm/` directory in the quickstart
project, not in the Python installation.

### Tracer Data Override

The optional section below selects a site-specific tracer root. Omit it, or
leave the value null, to resolve installed tracer plugins and the packaged
`data_core/data_tracer` catalogue. An explicit path is authoritative: PyAges
does not consult plugins or fall back to packaged data.

```yaml
tracers:
  data_directory: examples/natural/holten/prepared_tracers/data_tracer
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `data_directory` | path or null | `null` | Root containing one directory per tracer |

Tip: for quick overrides without editing YAML, you can use CLI options:
`pyages run --lpm <name> --mh-nsteps <n> --data-name <file> --data-dir <dir> config.yaml`

**Available LPM models:**

| Model | Parameters | Description |
|-------|------------|-------------|
| `beta_bounded` | `alpha`, `beta`, `tmin`, `delta` | Flexible beta density on a finite age interval |
| `dirac` | `mu` | Single age (piston flow) |
| `dirac_double` | `mu1`, `mu2`, `rate` | Binary mixing of two ages |
| `dirac_double_1_set` | `mufree`, `rate` | Constrained Double-Dirac variant with one free and one workflow-supplied fixed age |
| `exp` | `mu` | Exponential distribution |
| `exp_shifted` | `mu`, `shift` | Shifted exponential |
| `ig` | `mu`, `sigma` | Inverse Gaussian |
| `ig_shifted` | `mu`, `sigma`, `shift` | Shifted inverse Gaussian |
| `lognormal` | `mu`, `sigma` | Lognormal distribution with physical mean and standard deviation |
| `gamma` | `k`, `scale` | Gamma distribution |
| `generalized_gamma` | `alpha`, `power`, `scale` | Generalized gamma containing gamma and Weibull special cases |
| `lomax_truncated` | `shape`, `scale`, `max_age` | Heavy-tailed Lomax distribution with explicit finite truncation |
| `pem` | `tau_aq`, `n1`, `n_delta` | General partial exponential model over a finite screened interval |
| `uniform` | `tmin`, `delta` | Uniform distribution; equivalent to the linear/linear-piston flow family |
| `weibull` | `k`, `lambda` | Weibull distribution |
| `mix_exp_shifted` | `rate`, `mu1`, `mu2`, `shift` | Dirac plus shifted-exponential mixture |
| `mixture` | `weight`, `first__...`, `second__...` | Generic binary mixture; packaged as exponential plus inverse Gaussian |
| `shapefree_n_oldbin` | `z1`, `z2`, `z3` by default | Bounded piecewise-uniform shape-free model |
| `shapefree_smooth` | `z1`, `z2`, `z3` by default | Smooth shape-free Bernstein density on a fixed finite support |

The model-specific meaning of these parameters is defined in
{doc}`../science/lpm-reference`. The runtime registry remains authoritative:
use `pyages list lpms` to inspect the installed release.

### Run Section

```yaml
run:
  reachable_concentrations: true    # Explore feasible concentration domain
  objective_function: true          # Map objective function on parameter grid
  deterministic_inversion: false    # Run explicit L1/L2 point estimation
  metropolis_hastings: true  # Run MCMC calibration
  simplex: true         # Run simplex/FUQ calibration
```

All fields are boolean. The four historical fields default to `true` when the
`run` section or a field is omitted. `deterministic_inversion` defaults to
`false`, so existing schema-3 YAML files keep exactly their former execution
path and cost. Set unwanted analyses explicitly to `false`, especially for a
quick or non-interactive run.

### Reachable Concentrations Section

```yaml
reachable_concentrations:
  nmodels: 5000                     # Number of random samples
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `nmodels` | integer | 5000 | Number of parameter samples for exploration; at least 1 |

### Objective Function Section

```yaml
objective_function:
  nmodels: 10000                    # Grid resolution
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `nmodels` | integer | 10000 | Number of points in parameter grid; at least 1 |

The mapped column ``half_log_chi_square`` is $\tfrac12\log(\chi^2)$, not the likelihood or
the normalized residual norm stored in calibration result tables. See
{doc}`../scientific-methods` for the exact objective conventions.

### Fixed calibration parameters

Any calibration workflow may pin some LPM parameters while leaving the others
free. Values belong to the run configuration, not to the reusable model
`params.yaml`:

```yaml
calibration:
  fixed_parameters:
    shift: 12.0
```

The repository includes a complete runnable configuration that fits `mu` while
holding `shift` fixed:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_fixed_shift.yaml
```

Names must be parameters of the selected LPM and values must be finite, inside
both the mathematical domain and the packaged calibration range. At least one
parameter must remain free. When omitted, `fixed_parameters` defaults to `{}`
and all model parameters are calibrated as before.

Deterministic inversion, Simplex/FUQ, and Metropolis--Hastings all operate on
the reduced free-parameter vector. Fixed parameters remain part of the physical
LPM state used for every forward calculation, are omitted from posterior sample
columns and convergence diagnostics, and are recorded as
`fixed_parameter_<name>` metadata (or in the deterministic result's
`fixed_parameters` object). For MH `initialization.explicit_starts` therefore
contains only the free parameter names.

### Deterministic Inversion Section

```yaml
calibration:
  deterministic_inversion:
    loss: l2                         # l1 or squared l2
    scale: uncertainty              # absolute, relative, or uncertainty
    relative_floor: 1.0e-12         # Positive floor for relative denominators
    optimizer: powell               # powell, nelder-mead, or l-bfgs-b
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `loss` | string | `l2` | `l1` minimizes the sum of absolute scaled residuals; `l2` minimizes their sum of squares, not its square root |
| `scale` | string | `uncertainty` | `absolute` keeps concentration residuals, `relative` divides by `max(abs(observed), relative_floor)`, and `uncertainty` divides by the one-sigma observation error |
| `relative_floor` | positive finite number | `1.0e-12` | Minimum denominator used only by relative scaling; recorded even for the other scales so the complete specification is reproducible. Choose a value meaningful in the concentration units of the observations |
| `optimizer` | string | `powell` | Bounded SciPy optimizer; Powell is the derivative-free default and supports both L1 and L2 comparisons |

This section is consumed only when `run.deterministic_inversion: true`.
The workflow writes `Deterministic_Inversion/inversion_result.json`. Both that
file and `result_manifest.json` record `objective_name`, `objective_value`,
`loss`, `scale`, `relative_floor`, `chi_square`, and
`normalized_residual_rms`. The result also keeps `obj_function` as a
compatibility alias for `normalized_residual_rms`.

`objective_value` is the scalar actually minimized. `chi_square` is always the
uncertainty-standardized sum of squares, and `normalized_residual_rms` is
$\sqrt{\chi^2/n}$ without a fitted-degrees-of-freedom correction. These fields
therefore remain comparable even when a relative L1 objective selected the
solution. This deterministic choice is not passed to Simplex, FUQ, or
Metropolis--Hastings.

The equivalent one-run CLI override is:

```bash
pyages run config.yaml --deterministic-inversion \
  --objective-loss l1 --objective-scale relative
```

The CLI writes a temporary validated configuration beside the original YAML;
it does not edit the source file.

### Metropolis-Hastings Section

```yaml
calibration:
  metropolis_hastings:
    nsteps: 5000                    # Production transitions per chain
    burn_in: 0.2                    # Fraction discarded before retention
    thinning: 10                    # Retain every tenth post-burn-in state
    seed: 12345                     # null creates and records a fresh seed
    chains: 1                       # The same runner accepts every value >= 1
    initialization: {}
    proposal_tuning: {}
    proposal: {}
    diagnostics: {}
    tempered_fallback: {}          # Disabled unless explicitly enabled
    prior_option: false             # Include the configured prior
    likelihood: true
    display_traj: false
    max_convolution_error_rejections: 0
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `nsteps` | integer | 5000 | Number of production transitions per chain; at least 1, with the complete schedule required to retain at least one draw |
| `burn_in` | number | 0.2 | Fraction in `[0, 1)` discarded by the strict retention rule |
| `thinning` | integer | 10 | Retain iterations divisible by this value after strict burn-in; at least 1 |
| `seed` | non-negative integer or null | 12345 | Seed for the entire run; `null` generates a fresh recorded seed |
| `chains` | integer | 1 | Number of production chains; inter-chain diagnostics apply from 2 upward |
| `initialization` | object | `{}` | Initial-state policy described below |
| `proposal_tuning` | object | `{}` | Optional preliminary runs that learn a fixed proposal covariance; their draws are not posterior samples |
| `proposal` | object | `{}` | Production-chain move strategy described below |
| `diagnostics` | object | `{}` | Inter-chain qualification thresholds described below |
| `tempered_fallback` | object | `{}` | Optional pyPESTO adaptive parallel-tempering rescue, run only after ordinary MH fails required diagnostics |
| `prior_option` | boolean | false | Include prior probability in acceptance |
| `likelihood` | boolean | true | Use likelihood function |
| `display_traj` | boolean | false | Generate trajectory plots inside each production-chain directory (slow) |
| `max_convolution_error_rejections` | non-negative integer | 0 | Maximum candidate-proposal `ConvolutionError` values converted into audited rejections per chain; 0 preserves fail-fast behavior |

These launcher fields do not by themselves demonstrate MCMC convergence.
Acceptance, retention, prior, and proposal equations are given in
{doc}`../scientific-methods`; article results additionally require the
multiple-chain diagnostics described in {doc}`../science/inference`.
The operational calibration checklist is in {doc}`calibration`.

(one-to-many-chain-mh-configuration)=
### One-to-many-chain MH controls

There is no separate "single-chain mode" or `multichain.enabled` switch. One
chain is simply `chains: 1`; increasing that integer asks the same runner to
create more independent chains. This removes three formerly overlapping ways
of selecting the execution path.

```yaml
metropolis_hastings:
  nsteps: 5000
  thinning: 1
  chains: 4
  seed: 12345
  max_convolution_error_rejections: 0
  initialization:
    strategy: bounds_stratified
    explicit_starts: null
    max_attempts: 100
  proposal_tuning:
    enabled: true
    nsteps: 2000
    burn_in: 0.5
    relative_ridge: 1.0e-6
    proposal_multiplier: auto
    save_samples: false
  proposal:
    strategy: multiple_step_sizes
    coordinates: bounded_logit
    step_size_multipliers: [0.25, 1.0, 3.0]
    step_size_probabilities: [0.2, 0.7, 0.1]
  diagnostics:
    max_rhat: 1.01
    min_bulk_ess: 300.0
    min_tail_ess: 300.0
    require_convergence: true
  tempered_fallback:
    enabled: false
    temperatures: 6
    samples: 2000
    burn_in: 0.2
    thinning: 1
    max_temperature: 100.0
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `chains` | integer | 1 | Number of production chains; at least 1. Inter-chain diagnostics apply from 2 upward |
| `seed` | non-negative integer or null | 12345 | Root of independent initialization, tuning, and production streams; `null` generates a fresh seed that is recorded for replay |
| `max_convolution_error_rejections` | non-negative integer | 0 | Maximum candidate-proposal `ConvolutionError` values converted into audited rejections per chain; 0 preserves fail-fast behavior |
| `initialization` | object | see below | Policy used to construct one bounded start per chain |
| `proposal_tuning` | object | see below | Preliminary chains used only to learn a common, fixed production proposal covariance |
| `proposal` | object | see below | How each production chain uses that covariance to propose its next parameter values |
| `diagnostics` | object | see below | Production-chain qualification thresholds |
| `tempered_fallback` | object | see below | Disabled-by-default rescue after ordinary MH fails required diagnostics |

The convolution-error budget applies only after a valid initial state has
been established. Each handled error keeps the current Markov state, counts as
a rejected proposal, and is recorded in tuning or production metadata. The next
error after the configured budget raises `MHProposalEvaluationError`; this
prevents a persistent forward-model defect from being silently sampled as a
large zero-density region. Nonzero rejection counts require scientific review
and should be reported with the run.

`initialization` has these controls:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `strategy` | string | `bounds_stratified` | Applies one Latin-hypercube rule over the bounded parameter space for one or several chains |
| `explicit_starts` | array of mappings or null | null | Exactly one complete parameter mapping per chain; accepted only with `strategy: explicit` |
| `max_attempts` | integer | 100 | Maximum within-stratum retries for unresolved `bounds_stratified` candidates that fail the active-prior support check; currently unused by the other strategies; at least 1 |

The alternatives are `prior_sample`, which independently
draws each chain from the enabled and loaded prior, and `explicit`, which uses
the ordered mappings in `explicit_starts`. `prior_sample` requires
`prior_option: true` and a prior covering every parameter. Use `explicit` when
the exact start is part of the study protocol.
Every returned candidate is checked against the calibration ranges and, when the
prior is active, its support. `prior_sample` uses each prior marginal conditioned
on the operational interval through an exact bounded quantile. It does not
perform rejection sampling or consume `max_attempts`.

For `bounds_stratified`, one random permutation assigns a fixed marginal
stratum to each chain, while that chain's own initialization stream supplies
its within-stratum jitter. If a candidate fails the active-prior support check,
only unresolved chains redraw jitter inside their already assigned strata. A
successful result therefore remains a Latin hypercube; otherwise initialization
fails explicitly after `max_attempts`. Initialization never uses observations
or selects starts by likelihood.

#### What proposal tuning means

Metropolis--Hastings must decide how far, and in which combination of
parameters, to try moving at every iteration. A poor choice can produce many
rejections or very slow exploration. `proposal_tuning` runs short preliminary
chains to learn a useful *numerical geometry* for these moves:

1. start from the same dispersed initial states prepared for the real run;
2. observe how the parameters vary together during the preliminary chains;
3. estimate one covariance and freeze it before posterior production begins.

This phase does **not** estimate a second groundwater-age distribution. It does
not alter the observations, likelihood, prior, LPM, or calibration limits. Its
draws are tuning material only and are never appended to the posterior sample.
The production chains remain independent and use fresh random streams.

`proposal_tuning` has these controls:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | boolean | false | Run preliminary tuning chains before posterior production |
| `nsteps` | integer | 2000 | Transitions in each tuning chain; at least 4 and sufficient with `burn_in` to retain two draws |
| `burn_in` | number | 0.5 | Fraction in `[0, 1)` discarded before estimating the tuning covariance; at least two draws must remain |
| `relative_ridge` | number | 1.0e-6 | Non-negative, scale-aware diagonal regularization ensuring a usable covariance |
| `proposal_multiplier` | positive number or `auto` | `auto` | Scale applied to proposal standard deviations; `auto` uses $2.38/\sqrt{d}$ for $d$ parameters |
| `save_samples` | boolean | false | Persist preliminary draws as numerical evidence; they never enter the posterior sample |

The proposal covariance always uses the pooled-within-chain estimator: each
tuning chain is centered separately before their variations are combined. This
is not a prior covariance, a posterior covariance, or a covariance copied from
the first chain. The configured ridge is then added, and the resulting
covariance is held fixed for every production chain.

`proposal` has these controls:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `strategy` | `single_step_size` or `multiple_step_sizes` | `single_step_size` | Use one reference move size, or randomly alternate between several fixed move sizes |
| `coordinates` | `physical` or `bounded_logit` | `physical` | Propose directly in parameter units, or map every finite calibration interval to an unbounded numerical axis |
| `step_size_multipliers` | array of at least two positive numbers | `[0.25, 1.0, 3.0]` with `multiple_step_sizes` | Move sizes relative to the tuning covariance's reference standard deviation |
| `step_size_probabilities` | positive array summing to 1 | `[0.2, 0.7, 0.1]` with `multiple_step_sizes` | Probability of selecting each corresponding move size |

The two lists are paired by position. With the documented defaults, 20% of
the proposed moves are cautious (`0.25` times the reference size), 70% use the
reference size, and 10% are longer (`3.0` times the reference size). These are
several move sizes *within each chain*; they do not exchange states or
information between chains.

Use `physical` first: its covariance is expressed in the units of the model
parameters and is therefore easiest to inspect. Consider `bounded_logit` when
tuning or production chains repeatedly press against finite calibration limits.
It maps each open interval to the real line, applies the exact Jacobian Hastings
correction, and still reports physical parameter values. It does not repair
scientifically inappropriate bounds, and an exact-boundary starting value is
invalid because its transformed coordinate is infinite.

Fixing the coordinates, covariance, multiplier, and optional move-size lists
before production preserves the Markov-chain target while keeping tuning in a
separate tuning phase. `bounded_logit` and `multiple_step_sizes` are experimental
until representative-case qualification is archived. For tuning-enabled runs,
the default remains one step size in physical coordinates; without proposal tuning,
the existing componentwise proposal remains in use.

`diagnostics` has these controls:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_rhat` | number | 1.01 | Strict upper qualification limit for rank-normalized split-$\hat R$; greater than 1 |
| `min_bulk_ess` | number | 300.0 | Minimum bulk effective sample size; strictly positive |
| `min_tail_ess` | number | 300.0 | Minimum tail effective sample size; strictly positive |
| `require_convergence` | boolean | true | Require every applicable sampled or derived quantity to meet the gates before treating pooled draws as a qualified posterior; derived quantities that are constant across all retained production draws are reported but excluded |

When convergence is required, configuration validation also checks the
algorithmic ESS ceiling after splitting the retained chains. Following Stan,
antithetic chains may have ESS greater than their raw draw count, with a ceiling
of $N\log_{10}(N)$ for $N$ split draws. If a requested ESS cannot possibly be
reached, increase `nsteps`, reduce `thinning`, or set
`require_convergence: false` for an explicitly exploratory short run.

`tempered_fallback` has these controls:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | boolean | false | Enable the fallback; ordinary MH always runs first |
| `temperatures` | integer | 6 | Number of temperatures per independent ensemble; at least 2 |
| `samples` | integer | 2000 | Tempered transitions per temperature |
| `burn_in` | number | 0.2 | Fraction discarded from each cold chain |
| `thinning` | integer | 1 | Cold-chain retention interval |
| `max_temperature` | number | 100.0 | Hottest endpoint of the adaptive temperature ladder; greater than 1 |

The fallback requires at least two ordinary chains and required convergence.
It uses one independent tempered ensemble per configured chain and applies the
same diagnostic gates only to the temperature-one chains. Hot chains help move
between modes but are never pooled into the posterior. Install the optional
backend with `pip install "pyages[tempering]"`. If ordinary MH succeeds,
pyPESTO is neither imported nor run. If it fails, that result is retained in
`ordinary_mh_failed/` before the fallback result is written.
See {doc}`mcmc-strategies` for the decision order, exact automatic trigger,
cost model, result interpretation, and maintained real-backend test.

The single `seed` field controls the whole run for every chain count. Separate
derived streams keep
initialization, proposal-tuning, and production randomness reproducible without making
the production chains share a random-number stream. The first production seed
is unchanged when `chains` grows from 1 to a larger value, so adding chains does
not silently replace the original trajectory.

`display_traj: true` creates trajectory figures separately inside every
`chains/chain_<N>/` directory. Per-chain sample tables remain the stable input
for trace diagnostics; trajectory figures are a visual aid, not convergence
qualification. Direct Python callers may use `record_trajectory` to retain an
in-memory trajectory without creating a figure. This lower-level control and
`display_text` are not part of the YAML workflow.

### Simplex Section

```yaml
calibration:
  simplex:
    init_multiples_n: 3             # Initial simplex multiplier
    fuq_n: 30                       # Forward UQ sample count
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `init_multiples_n` | integer | 3 | Number of initial simplex configurations; at least 1 |
| `fuq_n` | integer | 30 | Number of samples for forward uncertainty; at least 1 |

### Output Section

```yaml
output:
  use_default: true                 # Use the configured PyAges result root
  directory: null                   # Required when use_default is false
  study_name: test_cases            # Namespace below the result root
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `use_default` | boolean | true | Use `PYAGES_RESULTS_DIR` or the user-level default root |
| `directory` | path or null | null | Custom root, required when `use_default` is false; a relative path is resolved beside this YAML file |
| `study_name` | non-empty string | `test_cases` | One safe result-directory component containing only letters, digits, `.`, `_`, or `-` |

The workflow creates `<root>/<study_name>/<data.name>/`. Keeping `study_name`
explicit in scientific profiles prevents a new run from replacing the public
result tree of a different study that happens to use the same data file.

---

## Temporal Workflow Configuration

Used with `pyages run <config.yaml>` and `workflow.kind: temporal`.

### Data Section

```yaml
data:
  file: examples/natural/ploemeur_temporal/data/ori_ploemeur_F09_2005_2024.txt
  error_rel: 0.2                    # Relative error (20%)
  missing_error_rel: 0.01           # Fallback for any remaining zero error
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | non-empty string | Yes | Path to an existing multi-date concentration file |
| `error_rel` | number or null | No | Relative error in `(0, 1)` applied to all rows if any input error is zero; default `null` |
| `missing_error_rel` | number | No | Fraction in `(0, 1)` of the uniform tracer-response scale used only for zero errors remaining after `error_rel`; default `0.01` |

Both transformations are applied before analysis. Their fractions, methods,
row indices, and counts are written under `details.observation_error_policy`
in the result manifest.

### LPM Section

```yaml
lpm:
  models: ["exp_shifted", "ig", "ig_shifted"]
  directory: data_core/data_lpm
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `models` | array or null | No | Unique, non-empty LPM identifiers without path separators; `null` selects `exp_shifted`, `ig`, and `ig_shifted`, while an explicit empty array is rejected |
| `directory` | path or null | No | Existing LPM parameters directory; defaults to packaged `data_core/data_lpm` |

Runtime schema 3 accepts only `lpm.models`; former spellings are rejected.

### Workflow Section

```yaml
workflow:
  kind: temporal
  mode: span                        # 'span' or 'successive'
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `kind` | string | Yes | Fixed discriminator `temporal` used by `pyages run` |
| `mode` | string | No (`span`) | Exactly `span` (one joint calibration) or `successive` (one calibration per distinct date) |

### Run Section

```yaml
run:
  deterministic_inversion: false   # Deterministic point estimate
  simplex: false                   # Simplex + forward uncertainty
  metropolis_hastings: true        # MH posterior sampling
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `deterministic_inversion` | boolean | false | Run the configured deterministic inversion for every date case and LPM |
| `simplex` | boolean | false | Run Simplex calibration and forward-uncertainty sampling for every date case and LPM |
| `metropolis_hastings` | boolean | true | Run Metropolis--Hastings for every date case and LPM |

At least one method must be enabled. Omitting the complete `run` section keeps
the historical temporal behavior exactly: MH is enabled and the two newly
available methods are disabled. Methods operate on independent clones of one
prepared tracer/date target, so enabling one cannot alter another method's
initial state.

### Calibration Section

```yaml
calibration:
  fixed_parameters: {}             # Optional parameter names and fixed values
  exploration_resolution: 20       # Forward-model preparation sample count
  posterior_draw_count: 10         # Draws used in temporal plots; 0 = automatic
  deterministic_inversion:         # Same objective as the single-date workflow
    loss: l2
    scale: uncertainty
    relative_floor: 1.0e-12
    optimizer: powell
  simplex:
    init_multiples_n: 3
    fuq_n: 30
  metropolis_hastings:
    nsteps: 5000                    # Production transitions per chain
    burn_in: 0.2                    # Burn-in fraction
    thinning: 10                   # Retention interval
    seed: 12345                    # null creates and records a fresh seed
    chains: 1
    max_convolution_error_rejections: 0
    prior_option: true              # Explicitly include configured LPM priors
    initialization: {}
    proposal_tuning: {}
    diagnostics: {}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `fixed_parameters` | object | `{}` | Optional parameter/value mapping applied to deterministic inversion, Simplex/FUQ, and MH; at least one LPM parameter must remain free |
| `exploration_resolution` | integer | 20 | Sample count used while preparing the temporal forward problem; at least 1 |
| `posterior_draw_count` | integer | 10 | Draws used for temporal outputs; 0 preserves the historical bounded `nsteps` rule when MH ran, otherwise derives a bounded count from the completed sample table |
| `deterministic_inversion` | object | `{}` | The exact same deterministic objective and optimizer model documented for the single-date workflow above |
| `simplex` | object | `{}` | The exact same Simplex/FUQ model documented for the single-date workflow above |
| `metropolis_hastings` | object | `{}` | The exact same MH model documented for the single-date workflow above |

The retention rule is zero-based and strict: a state is retained when
`iteration > burn_in * nsteps` and `iteration % thinning == 0`. Rejected
proposals retain the repeated current state, as required for a valid Markov
chain.

Every method field has exactly the same meaning and default in both workflows.
A one-chain run is therefore only `chains: 1`, not a different execution mode.
Temporal studies that use the priors declared in each LPM's `params.yaml` must say `prior_option: true`;
this scientific choice is no longer injected silently by the workflow. LPM
calibration ranges remain active and restrict the target independently of that
option.

### Reporting Section

```yaml
reporting:
  temporal: false                   # Time series plots
  distributions: false              # Parameter/concentration distributions
  concentrations_2d: false          # Pairwise concentration plots
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `temporal` | boolean | false | Write modeled concentration chronicles |
| `distributions` | boolean | false | Write posterior parameter summaries |
| `concentrations_2d` | boolean | false | Write pairwise concentration plots when `distributions` is also true; otherwise it has no effect |

### Output Section

```yaml
output:
  use_default: true                 # Use default results directory
  directory: ""                     # Custom directory (if use_default: false)
  study_name: temporal              # Safe namespace below the results root
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `use_default` | boolean | true | Use `PYAGES_RESULTS_DIR` or the user-level default root |
| `directory` | path or null | null | Custom root, required and created when `use_default` is false |
| `study_name` | non-empty string | `temporal` | One result-directory component containing only letters, digits, `.`, `_`, or `-`; `.` and `..` are rejected |

The result layout and the exact meaning of every generated table are defined
in {doc}`../reference/outputs`.

---

## LPM Parameter Files (params.yaml)

Each LPM model has a `params.yaml` file in `data_core/data_lpm/<model>/`.
PyAges supports version `1`; omitting `version` is equivalent to declaring
`version: 1`. Any other value is rejected before model construction.

### Structure

```yaml
model: ig                           # Model identifier
version: 1                          # Configuration version

parameters:
  - name: mu                        # Parameter name (used in code)
    label: mean_age                 # Human-readable label
    unit: year                      # Physical unit
    description: "Mean of the distribution."
    domain:                         # Formula validity, independent of inference
      min: 0.0
      min_inclusive: false
      max: null
    calibration_range: [0.1, 70.0] # Finite operational search range
    init: 10.0                      # Initial value for simplex
    step: 1.5                       # MH proposal step size
    prior:
      type: uniform                 # Prior distribution type
      min: 0.0                      # Prior minimum
      max: 100.0                    # Prior maximum
      unit: year

  - name: sigma
    label: std_age
    unit: year
    description: "Standard deviation parameter."
    domain: {min: 0.0, min_inclusive: false, max: null}
    calibration_range: [0.1, 70.0]
    init: 2.0
    step: 1.0
    prior:
      type: uniform
      min: 0.0
      max: 30.0
      unit: year

notes: "Optional notes about the model."
```

### Parameter Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Internal parameter name |
| `label` | string | No | Display label |
| `unit` | string | No | Physical unit; when present it must exactly match the constructor unit and contain no surrounding whitespace |
| `description` | string | No | Parameter description |
| `domain` | object | Yes for new files | Mathematical formula domain; `min` or `max` may be `null`, and endpoints are inclusive unless the corresponding `*_inclusive` flag is false |
| `calibration_range` | array | Yes for new files | Finite inclusive `[min, max]` used by optimizers and samplers |
| `init` | number | Yes | Initial value for optimization |
| `step` | number | Conditional | Proposal step used with `componentwise_source="model"` |
| `prior` | object | No | Prior distribution specification |

At LPM construction time, PyAges validates the runtime fields used by the
model: the YAML `model` identifier must match the requested LPM; parameter
names must be non-empty, unique, and exactly match the model constructor;
every `calibration_range` pair must contain finite numbers in ascending order
and lie inside `domain`; and each finite `init` value must lie inside its
inclusive calibration range. The constructor's
parameter order remains the canonical order for calibration vectors even when
the entries appear in another order in YAML.

The shared YAML loader validates `version`, `name`, `domain`,
`calibration_range`, `init`, and any supplied `step` or `prior`, then caches an
immutable schema. Cache reuse is
based on the exact file content, so replacing a file while preserving its size
and timestamp cannot return stale parameters. `ParameterManager` binds that
schema to the constructor's parameter set and order. A constructed model keeps
that document and schema snapshot: later file edits affect new models only.
Descriptive fields remain available in a defensive document copy; proposal
steps and priors are exposed from the same immutable runtime snapshot.

### Binary mixture parameter files

The registered `mixture` model adds one fixed section to the ordinary numeric
schema:

```yaml
model: mixture
version: 1

mixture:
  components: [exp, ig]

parameters:
  - name: weight
    unit: "-"
    domain: {min: 0.0, max: 1.0}
    calibration_range: [0.0, 1.0]
    init: 0.5

  - name: first__mu
    unit: year
    domain: {min: 0.0, min_inclusive: false, max: null}
    calibration_range: [0.1, 100.0]
    init: 10.0

  - name: second__mu
    # ordinary domain/range/init fields...

  - name: second__sigma
    # ordinary domain/range/init fields...
```

Exactly two registered component names are required. Their parameters must be
declared using `first__` and `second__` followed by every native component
parameter name. The declared units must also match those native parameters.
Nested mixtures are rejected.

When `lpm.directory` contains `<component>/params.yaml`, that sheet constructs
the corresponding child. Otherwise the child uses the parameter sheet supplied
by its own built-in or external provider. The top-level mixture sheet always
owns the flattened calibration ranges, initial values, steps, and priors used
for the mixture calibration. Its component ranges must remain inside the
mathematical domains of the child models.

The packaged `mixture` file is an immediately runnable `exp + ig` example. A
different pair is selected by supplying a study-specific directory containing
`mixture/params.yaml`. Current workflow configuration still uses the ordinary
string form `models: [mixture]`; comparing several differently configured
mixtures requires separate runs/directories.

A complete local parameter sheet, synthetic observations, and a calibration
that fixes the component shapes while recovering the weight are maintained in
`examples/synthetic/mixture_recovery_single_date/`. Run it with:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

`step` may be omitted when Metropolis-Hastings derives componentwise proposal
scales from parameter calibration ranges (the default). It is required for every parameter
when `MHConfig(componentwise_source="model")` is selected. When present, it
must be finite and strictly positive.

### Prior Distribution

```yaml
prior:
  type: uniform                     # 'uniform' or 'normal'
  min: 0.0                          # Prior minimum
  max: 100.0                        # Prior maximum
  unit: year                        # Must match the parameter unit exactly
```

For a normal prior, replace `min` and `max` with `mean` and `std`. A uniform
prior requires finite values with `min < max`; a normal prior requires a finite
mean and a finite, strictly-positive standard deviation. Unknown prior types
and incomplete prior mappings are rejected while loading `params.yaml`. When
parametric priors are enabled, every model parameter must define one. A prior
unit is optional, but when present the parameter must also declare a unit and
the two labels must be identical.

These fields answer three different questions:

1. `domain`: can the LPM formula be evaluated? For example, an exponential
   scale must be strictly positive, but it has no universal finite maximum.
2. `calibration_range`: what finite interval is this run allowed to search?
   It is a numerical and study-design choice inside the mathematical domain.
3. `prior`: how is probability weighted before seeing the observations?

The effective MH support is the intersection of the calibration range and the
prior support. A normal prior is therefore conditioned on the calibration
range; a uniform prior may narrow it further. Scientific analyses should
report all three choices. Schema 3 requires `calibration_range`; the former
`bounds` spelling is rejected. See {doc}`configuration-compatibility` before updating an
old parameter file.

---

## Tracer Configuration (tracer.yaml)

Each tracer has a YAML file in `data_core/data_tracer/<tracer>/<tracer>.yaml`.

### Structure

```yaml
# Unit of concentration
unit: pptv

# Optional scientific-use classification
qualification: qualified

# Recharge configuration
recharge: true                      # Load from recharge.csv
# recharge_constant: 100.0          # Or use constant value

# Optional: Radioactive decay
# half_life: 12.32                  # Published half-life in years
# decay_mean_lifetime: 17.77        # Alternative; do not set both

# Optional: Geoproduction
# production_rate: 0.0              # In-situ production rate

# Date range (auto-detected from recharge.csv if recharge: true)
# datemin: 1940.0
# datemax: 2025.0

# Optional interpretation record; it is exposed as tracer.scientific_scope
# scientific_scope:
#   model: ideal_radioactive_decay
#   included: [radioactive decay]
#   excluded: [gas exchange, site-specific corrections]
```

### Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `unit` | string | Yes | Concentration unit (pptv, TU, pmC, etc.) |
| `qualification` | enum | No | `qualified`, `idealized`, `site_specific`, `illustrative`, or `incomplete`; omitted means no declared qualification |
| `recharge` | boolean | Yes* | Load from recharge.csv |
| `recharge_constant` | number | Yes* | Constant concentration (if no chronicle) |
| `half_life` | number | No | Published radioactive half-life (years) |
| `decay_mean_lifetime` | number | No | Mean lifetime (years), alternative to `half_life` |
| `production_rate` | number | No | Geoproduction rate |
| `datemin` | number | No | Minimum valid date |
| `datemax` | number | No | Maximum valid date |
| `sampling` | enum | No | Recharge-history sampling: `linear` (default) or historical constant cells `left_cell` |
| `outside_oldest` | enum | No | Before the oldest knot: `zero` (default) or explicit `extend_oldest` compatibility policy |
| `scientific_scope` | mapping | No | Human-readable model, included processes, exclusions, and sources; exposed defensively by `Tracer.scientific_scope` |

For a recharge contribution, use either `recharge: true` or
`recharge_constant`. A programmatic or production-only tracer can omit both,
but still needs a valid date range.
`half_life` and `decay_mean_lifetime` are mutually exclusive.
Scientific numeric fields must be finite and cannot be YAML booleans.
`recharge` must itself be the boolean `true` or `false`: quoted text such as
`"false"` is rejected rather than treated as true. When both dates are given,
`datemin` must be strictly smaller than `datemax`.

The two history policies are part of the tracer's scientific signature. Use
`left_cell` with `extend_oldest` only when a source model or archived workflow
defines those conventions explicitly; PyAges does not infer them from the
tracer name.

Qualification metadata does not change the response equation. Catalogue
visibility and warnings are derived from it: `qualified` and `idealized` are
shown by default; the other values require deliberate selection. See
{doc}`tracer-catalog` for the packaged classifications and
{doc}`../dev/tracer-qualification` for the maintainer gate.

`qualification` is optional in user, external-provider, and existing tracer
files. Omitting it preserves historical availability and makes no scientific
qualification claim; no migration is required. PyAges' own packaged tracer
definitions nevertheless declare it explicitly so that their reviewed
classification is visible. That repository policy does not make the field part
of the required input schema. Technical usability is determined by
`pyages check tracer`, not by another YAML flag.

### Recharge Chronicle (recharge.csv)

```csv
date,concentration
1940.0,0.01
1950.0,0.55
1960.0,10.20
...
```

- First column: decimal year
- Second column: atmospheric concentration
- Header must be exactly `date,concentration`
- At least two finite rows are required
- Dates must be unique and strictly increasing

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PYAGES_RESULTS_DIR` | Root directory for output files | `~/results/PyAges` |

Set on Windows:
```bash
setx PYAGES_RESULTS_DIR "D:\results\PyAges"
```

Set on Linux/macOS:
```bash
export PYAGES_RESULTS_DIR="/path/to/results"
```

---

## Tips

### Faster Runs (for Testing)

```yaml
reachable_concentrations:
  nmodels: 1000                     # Reduce samples

calibration:
  metropolis_hastings:
    nsteps: 500                     # Fewer MCMC steps
```

### Longer Candidate Runs (for Production)

```yaml
reachable_concentrations:
  nmodels: 20000                    # More samples

calibration:
  metropolis_hastings:
    nsteps: 50000                   # More MCMC steps
    display_traj: true              # One figure set per production chain
```

More iterations do not by themselves establish convergence. Publication runs
should use multiple chains and the diagnostics in {doc}`../science/inference`.

### Reproducible Results

```yaml
calibration:
  metropolis_hastings:
    seed: 42                        # Fixed seed for one or many chains
```
