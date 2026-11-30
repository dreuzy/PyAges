# Running Examples

PyAges includes several example workflows demonstrating different use cases. This guide walks through each example and explains what they do.

The Python package and its shared scientific data can be installed from a
wheel, but the runnable material below lives in the source repository. Clone
or download the repository before using paths under `examples/`, `sites/`, or
`scripts/`. Those directories are deliberately not copied into the installed
package, so that site data and publication tooling are not mistaken for the
stable Python API.

## Available Examples

| Example | Description | Script |
|---------|-------------|--------|
| Synthetic recovery | Known-truth single-date teaching and multi-chain qualification | `run_lpm_recovery_single_date.py` / `pyages run` |
| Binary-mixture recovery | Known-truth deterministic recovery of one `exp + ig` mixture weight with fixed component shapes | `pyages run` |
| Ploemeur | Single-date teaching plus qualified multi-chain `exp_shifted` and prior-active `ig_shifted` profiles | `pyages run` |
| Holten | Example-local preparation, benchmark, and calibration reuse | `run_holten.py` |
| Ploemeur Temporal | Multi-date analysis and qualified full-span multi-chain profile | `pyages run` |

For a minimal, fast run, use the templates under `examples/templates/`.

### Binary-mixture recovery

The smallest complete `mixture` calibration is:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

The folder includes its observations, known truth, and a copyable
`data_lpm/mixture/params.yaml`. The calibration fixes `first__mu`,
`second__mu`, and `second__sigma` and recovers only `weight=0.35`. See
{doc}`../examples/mixture-recovery` for the interpretation and limitations.

## Example 1: Ploemeur (Single-Date Calibration)

The Ploemeur example demonstrates a complete calibration workflow for a single sampling date.

### Run the Example

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur.yaml
```

### What It Does

1. **Reachable Concentrations**: Explores which concentrations are physically achievable with the chosen LPM
2. **Objective Function Mapping**: Evaluates the misfit across the parameter space
3. **Metropolis-Hastings Calibration**: MCMC sampling to estimate parameter distributions
4. **Simplex Calibration**: Optimization-based calibration with forward uncertainty quantification

### Configuration File

```yaml
# examples/natural/ploemeur/exemple_ploemeur.yaml

schema_version: 3

workflow:
  kind: single_date

data:
  name: ploemeur_F09_2010.txt      # Input data file
  year: 2010                        # Reference year
  data_dir: data                    # Relative to this YAML file
  verbose: true
  missing_error_rel: 0.01

lpm:
  models: [exp_shifted]              # LPM model used by this example
  directory: ../../../data_core/data_lpm

run:
  reachable_concentrations: true    # Explore feasible domain
  objective_function: true          # Map objective function
  metropolis_hastings: true  # Run MCMC
  simplex: true         # Run simplex optimization

reachable_concentrations:
  nmodels: 5000                     # Number of samples

objective_function:
  nmodels: 10000                    # Grid resolution

calibration:
  metropolis_hastings:
    nsteps: 5000                    # MCMC iterations
    prior_option: false
    likelihood: true
    display_traj: false

  simplex:
    init_multiples_n: 3             # Initial simplex size
    fuq_n: 30                       # Forward UQ samples
```

### Output Files

Results are saved to `~/results/PyAges/test_cases/ploemeur_F09_2010.txt/` by
default because the dataset filename is the result-directory identifier:

| File | Description |
|------|-------------|
| `parameters_calibration.txt` | Calibrated parameter values |
| `results_calibration.txt` | Calibration summary statistics |
| `lpm_dist_calibrated.txt` | Posterior/calibration sample table: parameters, objective, concentrations, and derived columns |
| `lpm_stats_calibrated.txt` | Descriptive statistics for the sample-table numeric columns |
| `lpm_histo_calibrated_<parameter>.txt` | One histogram table for each model parameter |
| `concentration_times.png` | Concentration vs age plot |
| `concentrations_all_models.txt` | Model predictions for all tracers |

The result tables are UTF-8, tab-separated text files. The sample and
statistics tables include their pandas row index as the first column for
compatibility with existing readers. Before writing any of these tables,
PyAges verifies that all required parameter, objective, and concentration
columns are still present. Each individual table replaces an existing target
only after its complete content has been written successfully.

Reusable Python code should use the format-aware readers instead of repeating
the delimiter and index options manually:

```python
from pathlib import Path

from pyages.data_io.lpm_distribution import (
    read_distribution,
    read_histograms,
    read_statistics,
)

method_dir = Path("results/Metropolis_Hastings")
samples = read_distribution(method_dir / "lpm_dist_calibrated.txt")
statistics = read_statistics(method_dir / "lpm_stats_calibrated.txt")
histograms = read_histograms(
    method_dir / "lpm_histo_calibrated.txt",
    parameter_names=["mu"],
)

print(samples["mu"].mean())
print(statistics.loc["mean", "mu"])
print(histograms["mu"].head())
```

The histogram argument is the family base name. For example, requesting `mu`
from `lpm_histo_calibrated.txt` reads
`lpm_histo_calibrated_mu.txt`.

### Qualify the Ploemeur inference with multiple chains

The historical YAML above remains a mono-chain teaching example. The separate
PyAges 1.0.2 profile runs the F09 2010 MH inference with five chains,
a multi-chain pilot, no diagnostic thinning, and convergence-gated pooling:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_multichain.yaml
```

It costs 10,000 pilot plus 25,000 production transitions in the current
sequential runner. It checks fitted latent concentrations at the same three
observations used in the likelihood; it does not generate posterior predictive
observation-noise draws or reveal true field parameters. The complete protocol
is in {doc}`../examples/ploemeur-multichain`.

A second maintained profile exercises the three-parameter shifted inverse
Gaussian model and its canonical parametric prior:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_ig_shifted_prior_multichain.yaml
```

Its convergence, prior provenance, support contact, and interpretation limits
are recorded in {doc}`../examples/ploemeur-ig-shifted-prior-multichain`.

---

## Example 2: Holten

Holten keeps its site-specific preparation and article comparison logic in the
example directory, but reuses the validated single-date launcher core for the
calibration itself. The prepared tracer directory is passed explicitly through
generated launcher YAML files instead of patching global paths at runtime. Its
tracer sources can be mixed per tracer: for example, `3H` and `kr85` can stay
example-local while `39Ar` comes from `data_core/data_tracer/39Ar`.

### Run the Example

```bash
python examples/natural/holten/run_holten.py
```

### Useful Options

```bash
python examples/natural/holten/run_holten.py --mode prepare_only
python examples/natural/holten/run_holten.py --mode calibration_only
python examples/natural/holten/run_holten.py --wells 59-05,73-29
```

### Outputs

- Prepared datasets and tracer histories under `examples/natural/holten/generated/benchmark/prepared/`
- Pre-model figures under `examples/natural/holten/generated/benchmark/pre_model/`
- Local 4-bin comparison tables and figures under `examples/natural/holten/generated/benchmark/four_bin/`
- Standard calibration outputs under the configured results root via `pyages run`

---

## Example 3: Ploemeur Temporal (Multi-Date Analysis)

The temporal example demonstrates calibration across multiple sampling dates.
`span` fits one stationary LPM to the complete record; `successive` performs
separate fits by observation date and can be used to investigate apparent
changes, subject to the assumptions and diagnostics of each fit.

### Run the Example

```bash
pyages run examples/natural/ploemeur_temporal/ploemeur_temporal.yaml
```

For the maintained convergence-gated calibration over all 58 observations and
20 dates, run:

```bash
pyages run examples/natural/ploemeur_temporal/ploemeur_temporal_multichain.yaml
```

This extensive profile is documented in
{doc}`../examples/ploemeur-temporal-multichain`.

### Configuration File

```yaml
# examples/natural/ploemeur_temporal/ploemeur_temporal.yaml

schema_version: 3

data:
  file: data/ori_ploemeur_F09_2005_2024.txt  # Relative to this YAML file
  error_rel: 0.2                    # 20% relative error
  missing_error_rel: 0.01           # Fallback for remaining zero errors

lpm:
  models: ["exp_shifted", "ig", "ig_shifted"]  # Models to compare
  directory: ../../../data_core/data_lpm

workflow:
  kind: temporal
  mode: span                        # 'span' or 'successive'

run:
  deterministic_inversion: false   # Point estimate on each case/LPM target
  simplex: false                   # Simplex + forward uncertainty
  metropolis_hastings: true        # Historical temporal default

calibration:
  exploration_resolution: 20       # Forward-model preparation sample count
  posterior_draw_count: 0           # Automatic plotted-posterior sample count
  metropolis_hastings:
    nsteps: 3000                    # MCMC steps
    burn_in: 0.2                    # Burn-in fraction
    thinning: 10                    # Keep one draw in ten
    seed: 12345                     # Supplying a seed makes the run reproducible
    prior_option: true              # Include the LPM priors explicitly

reporting:
  temporal: true                    # Generate time series plots
  distributions: true               # Generate distribution plots
  concentrations_2d: false          # Disable 2D concentration pair plots

output:
  study_name: ploemeur_temporal
  use_default: true
  directory: ""
```

### Workflow Modes

- **`span`**: each enabled method calibrates once using all dates simultaneously
- **`successive`**: each enabled method calibrates independently for every observation date

Any combination of deterministic inversion, Simplex/FUQ, and MH can be enabled.
An older temporal YAML without `run` still executes MH only. Deterministic and
Simplex/FUQ outputs receive explicit method subdirectories; temporal MH files
remain directly in the LPM directory for backward compatibility.

### Output Structure

Results depend on the selected workflow mode:

```
~/results/PyAges/ploemeur_temporal/
\\-- ori_ploemeur_F09_2005_2024/
    +-- span/
    |   \\-- span_full/
    |       +-- 00_observations_overview.png
    |       +-- exp_shifted/
    |       +-- ig/
    |       \\-- ig_shifted/
    \\-- successive/
        +-- date_2005/
        +-- date_2010/
        \\-- ...
```

The example notebook is `examples/natural/ploemeur_temporal/exemple_ploemeur_temporal.ipynb`.

---

## Data Input Format

### Single-Date Format

The input file should be a tab or space-separated text file:

```
element     concentration   error   unit    date
cfc11       245.5          10.0    pptv    2010.0
cfc12       520.3          15.0    pptv    2010.0
sf6         8.2            0.5     pptv    2010.0
```

Required columns:
- `element`: Tracer name (must match names in `data_core/data_tracer/`)
- `concentration`: Measured value
- `error`: Measurement uncertainty (absolute)
- `unit`: Concentration unit
- `date`: Sampling date (decimal year)

### Multi-Date Format

Same format but with multiple dates:

```
element     concentration   error   unit    date
cfc11       250.0          10.0    pptv    2005.0
cfc11       245.5          10.0    pptv    2010.0
cfc11       240.0          10.0    pptv    2015.0
sf6         7.5            0.5     pptv    2005.0
sf6         8.2            0.5     pptv    2010.0
sf6         9.0            0.5     pptv    2015.0
```

---

## Customizing Examples

### Change the LPM Model

Edit the single item in `lpm.models`:

```yaml
lpm:
  models: [ig]  # Use inverse Gaussian instead
```

Run `pyages list lpms` for the installed registry. The current source tree
contains `dirac`, `dirac_double`, `dirac_double_1_set`, `exp`, `exp_shifted`,
`beta_bounded`, `gamma`, `generalized_gamma`, `ig`, `ig_shifted`, `lognormal`,
`lomax_truncated`, `mix_exp_shifted`, `mixture`, `pem`, `shapefree_n_oldbin`,
`shapefree_smooth`, `uniform`, and `weibull`.

---

## Add Your Own Data File (choose LPM + tracers)

This is the recommended workflow to analyze a new dataset with a chosen LPM
and tracer set.

### 1) Prepare your data file

Create a tab- or space-separated file with the required columns:

```
element     concentration   error   unit    date
cfc11       245.5          10.0    pptv    2010.0
cfc12       520.3          15.0    pptv    2010.0
sf6         8.2            0.5     pptv    2010.0
```

Each `element` value must match a tracer name found under
`data_core/data_tracer/` (or a site-specific tracer directory).

### 2) Choose your LPM model

Pick a model name from the registry (e.g., `exp`, `ig`, `exp_shifted`) and
ensure its parameter files exist under `data_core/data_lpm/<model>/params.yaml`.

### 3) Create a YAML config (single-date)

```yaml
schema_version: 3

workflow:
  kind: single_date

data:
  name: my_site_2010.txt
  year: 2010
  data_dir: data
  missing_error_rel: 0.01

lpm:
  models: [exp_shifted]
  directory: ../../data_core/data_lpm

run:
  reachable_concentrations: true
  metropolis_hastings: true
  simplex: false
```

Run:
```
pyages run examples/my_site/my_config.yaml
```

### 4) Multi-date variant (temporal)

If your file contains multiple dates, use the temporal launcher:

```
schema_version: 3

data:
  file: data/ori_my_site_2005_2024.txt
  error_rel: 0.2
  missing_error_rel: 0.01

lpm:
  models: ["exp_shifted", "ig"]
  directory: ../../data_core/data_lpm

workflow:
  kind: temporal
  mode: span
```

Run:
```
pyages run examples/my_site/my_temporal.yaml
```

### 5) Add or update tracers (if needed)

If your `element` names are not available in `data_core/data_tracer/`, create a
new tracer configuration (see `adding-tracer.md`) and point your data file to
those tracer names.

### Adjust MCMC Settings

For a longer exploratory one-chain result (slower):

```yaml
calibration:
  metropolis_hastings:
    nsteps: 20000   # More iterations
    display_traj: true  # Save trajectory figures for every production chain
```

Treat this as a candidate run, not as a convergence certificate. For
qualification, use the complete multi-chain block and report folded
rank-normalized split-$\hat R$, bulk/tail ESS, Monte Carlo uncertainty, starts,
seeds, proposal covariance, and per-chain acceptance as described in
{doc}`multichain-mh`.

For quick testing (faster):

```yaml
calibration:
  metropolis_hastings:
    nsteps: 1000    # Fewer iterations
```

### Disable Specific Analyses

```yaml
run:
  reachable_concentrations: false   # Skip this step
  objective_function: false         # Skip this step
  metropolis_hastings: true
  simplex: false        # Skip this step
```

---

## Troubleshooting

### "FileNotFoundError: data file not found"

Check that:
1. The `data_dir` path is correct. In schema 3 it starts from the directory
   containing the YAML file, not from the terminal's current directory.
2. The input file exists in the specified location

### "Unknown LPM type"

Run `pyages list lpms` to see available LPM models.

### "Tracer not found"

Ensure the tracer name in your data file matches a directory in `data_core/data_tracer/`.

### Results not appearing

Check the results directory:
- Default: `~/results/PyAges/`
- Override with: `PYAGES_RESULTS_DIR` environment variable
