# Running and interpreting the examples

The examples answer different hydrological questions. They are not merely
demonstrations that a command runs: each one has a stated dataset, age model,
expected result, and interpretation limit. Start with the synthetic case if
you are new to PyAges, because it is the only example where the generating
parameters are known.

The Python package and its shared scientific data can be installed from a
wheel, but the runnable material below lives in the source repository. Clone
or download the repository before using paths under `examples/`, `sites/`, or
`scripts/`. Those directories are deliberately not copied into the installed
package, so that site data and publication tooling are not mistaken for the
stable Python API.

## Which example should I use?

| Example | Hydrological question and data | Result to inspect | Detailed page |
| --- | --- | --- | --- |
| Synthetic recovery | Can the method recover a shifted-exponential age distribution from four tracer values generated with known parameters? | Recovery of `mu=28 yr`, `shift=4 yr`, and their sum; the example also shows that two individual parameters can be less identifiable than mean transit time. | {doc}`../examples/synthetic-recovery` |
| Binary mixture | Can one recover the fraction of an exponential young component mixed with a fixed inverse-Gaussian component? | The fitted mixture weight should recover the known value `0.35`; this is a software and interpretation check, not a field model. | {doc}`../examples/mixture-recovery` |
| Ploemeur, one date | What shifted-exponential distributions are compatible with the three CFC observations from well F09 in 2010? | Plausible parameter ranges, modeled versus observed concentrations, and sampling diagnostics; the true field parameters are unknown. | {doc}`../examples/ploemeur-multichain` |
| Holten | Can PyAges reproduce the four published age fractions for seven drinking-water wells using $^3$H/$^3$He, $^{85}$Kr, and $^{39}$Ar? | Across 28 fractions, the mean absolute difference from Visser et al. (2013) is `0.00545`. | {doc}`../science/case-studies` |
| Ploemeur, time series | What one stationary age distribution best explains all 58 observations from 20 sampling dates at F09? | Time-dependent concentration fit and convergence diagnostics. It does not estimate a different age distribution at every date. | {doc}`../examples/ploemeur-temporal-multichain` |
| Albuquerque | Is a five-bin, 0–120 year distribution sufficient for the three available tracers? | The calculation is internally consistent but does not reproduce carbon-14 and is deliberately classified `not_qualified`. | {doc}`../examples/albuquerque` |

“Metropolis--Hastings” (MH) below means that PyAges explores many plausible
parameter combinations and retains a sample of their conditional probability.
Running several independent chains helps detect unstable exploration. Passing
those numerical checks does not prove that the chosen age model is a good
description of the aquifer.

For a minimal, fast run, use the templates under `examples/templates/`.
`smoke_multichain.yaml` is the copyable example for the optional
`proposal` block. It exercises bounded-logit coordinates and several fixed
step sizes, but its short chains are an installation test rather than a
scientific qualification.

### Binary-mixture recovery

The smallest complete `mixture` calibration is:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

The folder includes its observations, known truth, and a copyable model
definition. The component ages and the spread of the inverse-Gaussian
component are kept fixed; only the proportion assigned to the first component
is estimated. The known value is `weight=0.35`. See
{doc}`../examples/mixture-recovery` for the result and its limits.

## Example 1: Ploemeur (Single-Date Calibration)

Ploemeur is a fractured crystalline aquifer in Brittany that has been pumped
for drinking-water supply since 1991. The example uses CFC-11, CFC-12, and
CFC-113 from well F09 in 2010. These three tracers do not provide a known
“true age”; they constrain a chosen distribution of transit times. The site
context and monitoring network are described by the
[H+ Ploemeur--Guidel observatory](https://hplus.ore.fr/en/ploemeur/).

### Run the Example

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur.yaml
```

### What It Does

1. **Reachable concentrations:** shows the combinations of CFC concentrations
   produced when the age-model parameters vary over their declared ranges.
   An observation outside this cloud cannot be reproduced by that model and
   those ranges.
2. **Misfit map:** shows where modeled and observed concentrations disagree
   least. A broad valley or several minima indicates ambiguity.
3. **Probability exploration (MH):** samples parameter combinations after
   accounting for the stated observation errors and, when enabled, the prior.
4. **Direct search (Simplex/FUQ):** finds a low-misfit solution and propagates a
   small set of parameter perturbations through the forward calculation.

The maintained five-chain profile passes its numerical sampling checks and
recomputes representative fitted concentrations independently. This is an
in-sample check of the 2010 observations, not a validation against known field
parameters or future samples.

### Configuration File

```yaml
# examples/natural/ploemeur/exemple_ploemeur.yaml

schema_version: 3

workflow:
  kind: single_date

data:
  name: ploemeur_F09_2010.txt       # Table containing the three observations
  year: 2010                        # Sampling year used in labels and metadata
  data_dir: data                    # Folder beside this configuration file
  verbose: true                     # Show data-loading checks in the terminal
  missing_error_rel: 0.01           # Fallback only where an error is zero

lpm:
  models: [exp_shifted]             # Delayed exponential age distribution
  directory: ../../../data_core/data_lpm

run:
  reachable_concentrations: true    # Draw the concentrations the model can reach
  objective_function: true          # Draw the parameter-space misfit
  metropolis_hastings: true         # Explore plausible parameter combinations
  simplex: true                     # Also obtain a direct-search solution

reachable_concentrations:
  nmodels: 5000                     # Parameter combinations in the model cloud

objective_function:
  nmodels: 10000                    # Parameter combinations in the misfit map

calibration:
  metropolis_hastings:
    nsteps: 5000                    # Proposed parameter moves in this teaching run
    prior_option: false             # Do not add a parameter prior to the likelihood
    likelihood: true               # Weight residuals using observation errors
    display_traj: false             # Do not save a trajectory plot for this run

  simplex:
    init_multiples_n: 3             # Three search starts per observation draw
    fuq_n: 30                       # Thirty observation-error realizations
```

### Meaning of the configuration parameters

| Parameter | Hydrological or practical meaning | Effect of changing it |
| --- | --- | --- |
| `schema_version` | Version of the configuration vocabulary, not the PyAges version. | Do not change it for a scientific sensitivity test. |
| `workflow.kind` | `single_date` means that all rows describe one sampling occasion and one common age distribution. | Use `temporal` when several sampling dates are analyzed together. |
| `data.name`, `data.data_dir` | Identify the observation table and its folder. | Changing either selects different measurements; it is a data change, not a numerical option. |
| `data.year` | Descriptive reference year written to labels and result metadata. The dates in the observation rows drive the forward calculation. | Changing it reorganizes metadata but does not shift the tracer history used by this workflow. |
| `data.missing_error_rel` | Last-resort uncertainty for rows whose stated error is zero, expressed as a fraction of a tracer-specific response scale. | A larger value gives those rows less influence. It must be justified; it is not a measured analytical error. |
| `lpm.models` | Mathematical form of the age distribution. Here `exp_shifted` has a minimum delay `shift` followed by an exponential tail of mean `mu`. | A different LPM is a different hydrogeological hypothesis, not merely another fitting option. |
| `lpm.directory` | Location of the files defining parameter ranges, starting values, and priors. | Custom files can change the allowed ages and therefore the answer. |
| `run.*` | Selects which complementary views or estimation methods are calculated. | Disabling a block saves time but removes its figures or result tables. |
| `reachable_concentrations.nmodels` | Number of model realizations used to show the feasible tracer domain. | More realizations fill the cloud more densely but do not add observations. |
| `objective_function.nmodels` | Number of parameter combinations used to draw the misfit surface. | More points give a smoother map at greater cost. |
| `nsteps` | Length of the MH exploration. | More steps can reduce Monte Carlo noise, but cannot repair a poor LPM or missing tracer information. |
| `prior_option` | Whether the parameter priors in the LPM definition contribute to the probability calculation. | Turning it on can materially change weakly constrained results and must be reported. |
| `likelihood` | Uses the observation-error model when comparing measured and modeled concentrations. | It should normally remain `true` for probabilistic interpretation. |
| `display_traj` | Requests plots showing how sampled values evolve during the calculation. | Useful for diagnosis; it does not change the scientific result. |
| `init_multiples_n`, `fuq_n` | For each of `fuq_n` observation-error realizations, run the direct search from `init_multiples_n` starting points. Here this means 90 optimizations. | Larger values examine more error realizations and starting points at greater cost; they do not turn FUQ into a posterior distribution. |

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

Begin with the concentration figure and the calibration summary: first ask
whether all three tracers are explained within their stated errors, then look
at parameter dependence and numerical diagnostics. The detailed table format
and the optional Python readers are documented in {doc}`../reference/outputs`.

### Qualify the Ploemeur inference with multiple chains

The YAML above is a short, one-chain teaching run. For a result that checks
whether independent explorations agree, use the separate five-chain profile:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_multichain.yaml
```

It checks agreement among chains and recomputes fitted concentrations at the
same three observations used for calibration. It does not simulate new
measurement noise, predict an independent sample, or reveal true field
parameters. The numerical settings and observed results are in
{doc}`../examples/ploemeur-multichain`.

A second maintained profile exercises the three-parameter shifted inverse
Gaussian model and its canonical parametric prior:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_ig_shifted_prior_multichain.yaml
```

Its convergence, prior provenance, support contact, and interpretation limits
are recorded in {doc}`../examples/ploemeur-ig-shifted-prior-multichain`.

---

## Example 2: Holten

Holten is a drinking-water well field in the Netherlands. Visser et al. (2013)
used $^3$H/$^3$He, $^{85}$Kr, and $^{39}$Ar to estimate the fractions of water
in four age classes: 0–20, 20–40, 40–60, and more than 60 years. See the
[original Water Resources Research article](https://doi.org/10.1002/2013WR014012).

The example prepares the published observations and local tracer histories,
then compares PyAges with the published fractions for seven wells. Across the
28 fractions, the mean absolute difference is `0.00545`, the root-mean-square
difference is `0.00705`, and the largest absolute difference is `0.01799`.
These values validate this documented reproduction; they do not establish that
four bins are the best description of every well field.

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

| Option | Meaning |
| --- | --- |
| `--mode full` | Prepare inputs, run the calculation, and rebuild the published comparison. |
| `--mode prepare_only` | Check and convert observations and tracer histories without estimating age fractions. Use this first when auditing units or source data. |
| `--mode calibration_only` | Run the configured calibration from prepared inputs without rebuilding every comparison product. |
| `--mode compare_only` | Rebuild tables and figures that compare PyAges with Visser et al. |
| `--wells ...` | Restrict the calculation to named wells. This changes the processed subset, not the data for each selected well. |

### Outputs

- Prepared datasets and tracer histories under `examples/natural/holten/generated/benchmark/prepared/`
- Pre-model figures under `examples/natural/holten/generated/benchmark/pre_model/`
- Local 4-bin comparison tables and figures under `examples/natural/holten/generated/benchmark/four_bin/`
- Standard calibration outputs under the configured results root via `pyages run`

The most informative products for a hydrological review are the prepared
observation table, the tracer-history plots, and the four-bin comparison table.
The complete assumptions—including the prescribed old-water end member and the
special treatment of tritiogenic $^3$He—are in
{doc}`../science/case-studies`.

---

## Example 3: Ploemeur Temporal (Multi-Date Analysis)

This example uses 58 CFC observations collected at 20 dates from Ploemeur well
F09. Its main question is whether one **stationary** age distribution can
explain the full concentration record. In `span` mode, every date helps
constrain that one distribution. In `successive` mode, dates are fitted
separately; apparent changes must then be interpreted cautiously because each
date may contain different tracers and information.

The maintained four-chain `span` profile passes its registered numerical
checks (maximum $\hat R=1.003728$; minimum bulk effective sample size
`1766.99`). Its normalized fitted-response RMSE is `0.9177`, but one CFC-11
observation in 2021 has a normalized residual of `4.6015`. The global summary
therefore must not hide the local mismatch. Full results and limits are in
{doc}`../examples/ploemeur-temporal-multichain`.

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
  file: data/ori_ploemeur_F09_2005_2024.txt  # Multi-date observation table
  error_rel: 0.2                    # Use 20% error if any input error is zero
  missing_error_rel: 0.01           # Last fallback for any zero still remaining

lpm:
  models: ["exp_shifted", "ig", "ig_shifted"]  # Age-distribution hypotheses
  directory: ../../../data_core/data_lpm

workflow:
  kind: temporal
  mode: span                        # One fit to all dates; or use successive

run:
  deterministic_inversion: false   # Do not run direct point estimation
  simplex: false                   # Do not run the direct-search/FUQ path
  metropolis_hastings: true        # Explore conditional parameter probability

calibration:
  exploration_resolution: 20       # Samples used to prepare each forward problem
  posterior_draw_count: 0          # Let PyAges choose the plotted sample count
  metropolis_hastings:
    nsteps: 3000                    # Proposed moves in this short teaching run
    burn_in: 0.2                    # Discard the first 20% initial states
    thinning: 10                    # Save one state every ten iterations
    seed: 12345                     # Repeat the same pseudo-random sequence
    prior_option: true              # Include the declared parameter priors

reporting:
  temporal: true                    # Plot observations and modeled time series
  distributions: true              # Plot parameter and concentration summaries
  concentrations_2d: false         # Skip pairwise concentration plots

output:
  study_name: ploemeur_temporal     # Name of the result subdirectory
  use_default: true                 # Use the standard user results folder
  directory: ""                    # Used only when use_default is false
```

### Meaning of the temporal parameters

| Parameter | Meaning for the study | Point requiring attention |
| --- | --- | --- |
| `data.file` | Table containing tracer, concentration, uncertainty, unit, and sampling date for every observation. | Adding or removing dates changes the information used by the fit. |
| `error_rel` | If any input uncertainty is zero, replace the uncertainty of all rows by this fraction of their concentration. Here `0.2` means 20%. | This is a declared uncertainty policy, not an analytical precision measured in the laboratory. |
| `missing_error_rel` | Final fallback based on the tracer response scale if a zero uncertainty remains. | Every replaced row is recorded in the result manifest. |
| `lpm.models` | Age-distribution families compared separately. | Similar fits from different families can imply different age distributions; compare residuals and assumptions, not only the best score. |
| `workflow.mode` | `span` estimates one common distribution from all dates; `successive` estimates one distribution per date. | `successive` can confuse changes in available tracers or errors with real hydrogeological change. |
| `exploration_resolution` | Number of samples used when preparing the forward response for each date and model. | It controls numerical preparation, not the number of field observations. |
| `posterior_draw_count` | Number of retained parameter rows used to draw reporting curves; zero selects a bounded automatic value. | It changes plot density, not the underlying calibration. |
| `nsteps` | Number of proposed MH moves. | A longer run improves numerical exploration only if chains mix; it does not add hydrological information. |
| `burn_in` | Initial fraction not used in summaries. | It removes sensitivity to the starting phase but cannot rescue a non-converged chain. |
| `thinning` | Interval between saved states. | It reduces file size; aggressive thinning discards information and is not a substitute for convergence. |
| `seed` | Starting value for the pseudo-random calculation. | Keeping it fixed makes exact reruns possible; it is not a physical parameter. |
| `prior_option` | Includes prior information from the LPM parameter file. | Priors can influence weakly constrained parameters and must be reported. |
| `reporting.*` | Selects figures to write after calculation. | These switches affect presentation, not the fitted values. |
| `output.*` | Chooses the name and root folder for results. | These fields organize files and have no scientific effect. |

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

## Example 4: Albuquerque (a useful negative result)

The Albuquerque example combines tritium, carbon-14, and CFC-113 from a 2007
public-supply-well dataset. It tests a five-bin distribution whose last bin
ends at 120 years. The calculation produces valid fractions and fits the two
young tracers, but the fitted carbon-14 residual is about 65.77 stated standard
errors and the independent chains do not agree sufficiently
($\hat R\approx1.36$). The correct result is therefore `not_qualified`.

This is valuable because it shows the difference between a calculation that
finishes and a hydrogeological hypothesis supported by the observations. The
site description suggests a much older component than the local 120-year
support permits. See {doc}`../examples/albuquerque` for the commands, data
limitations, and changes required before treating it as a field benchmark.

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

| Column | Meaning | Checks before calibration |
| --- | --- | --- |
| `element` | Tracer identifier, such as `cfc11` or `sf6`. | It must match an available tracer definition and the preparation applied to the laboratory result. |
| `concentration` | Measured or already converted tracer value. | It must use the same physical scale as the recharge history. PyAges checks unit labels but does not convert dissolved concentrations to atmospheric mixing ratios. |
| `error` | Absolute standard uncertainty used to weight the residual. | Do not enter a percentage here. For a 20% error, calculate `0.20 × concentration` unless the workflow explicitly declares a relative-error policy. |
| `unit` | Unit of `concentration` and `error`. | It must exactly match the modeled tracer unit. |
| `date` | Sampling date in decimal years. | Use a documented conversion from calendar dates; the date determines which part of the recharge history is convolved. |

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

Do not select an LPM only because it gives the smallest residual. The model is
a hypothesis about mixing and the distribution of travel times. Compare its
shape and parameters with the conceptual hydrogeological model, the screened
interval, expected recharge pathways, and the time ranges to which the chosen
tracers are sensitive. General background and practical LPM guidance are
provided by Małoszewski and Zuber (1982) and Jurgens et al. (2012), listed in
{doc}`../reference/scientific-literature`.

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

Treat this as a longer exploratory run, not as proof of stability. For a result
to report, use several independent chains and examine whether they agree,
whether enough effectively independent values were obtained, whether the
result touches imposed parameter bounds, and whether the modeled tracers fit
without systematic residuals. The numerical terms and recommended checks are
explained in {doc}`multichain-mh`; their statistical source is Vehtari et al.
(2021), listed in {doc}`../reference/scientific-literature`.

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

## External references used in these examples

The principal external sources are collected and annotated in
{doc}`../reference/scientific-literature`. In particular:

- Jurgens et al. (2012) describes practical LPM interpretation with multiple
  tracers and time series;
- Visser et al. (2013) is the source study for the Holten comparison;
- the H+ observatory documents the Ploemeur hydrogeological setting;
- Vehtari et al. (2021) defines the modern multi-chain diagnostics used to
  assess numerical sampling.
