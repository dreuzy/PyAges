# Workflow outputs and result manifests

This page defines the machine-readable files written by the installed
single-date and temporal workflows. Unless stated otherwise, text tables use
UTF-8 encoding and tab separators even though their historical extension is
`.txt`.

The result root is selected once when `pyages.config.paths` is imported:

1. `PYAGES_RESULTS_DIR`, when the environment variable is non-empty;
2. otherwise `~/results/PyAges`.

Temporal configurations can instead select an explicit root with
`results.use_default: false` and `results.directory`.

## Completion contract

Both public workflows write `result_manifest.json` **last** after success. A
required multi-chain convergence gate that rejects an otherwise completed
calculation writes the same file with `status: failed` after preserving the
chain and diagnostic evidence. Other execution failures can leave no
manifest. A directory without a manifest whose `status` is `complete` is not a
completed workflow result, even if it contains apparently usable intermediate
files.

Once a workflow has resolved its target result directory, it creates a hidden
sibling staging directory derived from a fresh `run_id`. A preceding published
tree, including its terminal manifest, remains intact while the new run is in
progress. New artifacts are written only into staging; its state journal
contains the complete UUID and the identity of the publication it may replace.
On success, or on rejection by a required scientific gate, the terminal tree is
verified again and promoted over that exact preceding publication by
same-filesystem renaming. A compare-and-swap check rejects a stale concurrent
promotion. Consequently a terminal directory contains artifacts from exactly
one run. Other exceptions leave the staging journal at `status: started` for
inspection, while the deterministic result directory continues to identify
the last successfully published terminal run, if one exists.

Journal and terminal-manifest control files must be real regular files. The
artifact, publication-token, and nested-stage traversals fail closed on any
symbolic link, Windows junction, special file, unreadable directory, or entry
that changes type while it is inspected. Such a tree is never diagnosed as
promotable and cannot be published as self-contained evidence. The hierarchy
lock is likewise a no-follow regular file in a private directory owned by the
current operating-system user; it serializes every PyAges result hierarchy
operation performed by that user.

The same fail-closed rule applies to nested names reserved for stages
(`.pyages-<12 characters>`). Any such entry below an incoming or replaced tree
blocks promotion, even when its journal is missing or corrupt. PyAges cannot
prove that an unreadable candidate is abandoned, so it preserves both the
candidate and the previous publication for manual inspection instead of
silently deleting either one.

## Interrupted-stage operations

PyAges never removes an interrupted stage automatically. Inventory a result
root or any common ancestor with:

```console
pyages stages inspect <root>
pyages stages inspect <root> --json
```

Inspection is recursive and performs no explicit filesystem write. It does not
open the promotion lock. Each candidate reports:

- journal validity and the complete `run_id`;
- whether `result_manifest.json` is absent, unsealed, sealed, or invalid;
- whether the current artifacts match a valid sealed manifest;
- whether the public result tree still matches the journal's compare-and-swap
  token;
- a point-in-time `promotable_now` diagnosis and explicit issues.

`promotable_now` is diagnostic only. Normal workflow promotion repeats all
checks under the hierarchy lock. An unsealed stage may still belong to a live
workflow: age, an available lock, and `status: started` do not prove that its
owner has stopped.

After stopping or otherwise excluding the owning workflow, preserve an
unwanted stage outside automatic discovery with:

```console
pyages stages quarantine <stage-directory> --run-id <complete-uuid> --yes
```

The UUID acknowledgement prevents selection of a similarly named stage. The
command validates the managed journal and sibling relationship both before and
under the same user-global hierarchy lock used by promotion, then atomically renames
the complete tree to `.pyages-quarantine-<run-prefix>` beside it. It does not
delete or rewrite evidence. It refuses an invalid journal, link or junction,
UUID mismatch, or occupied quarantine destination. Inspect corrupted candidates
manually; PyAges deliberately provides no forced deletion or automatic purge.
Because quarantine requires a valid journal, a reserved candidate with a
missing or corrupt journal must first be investigated and preserved manually;
it must never be renamed merely to make a parent promotion pass.

Quarantine is an administrative preservation action, not an automatic resume
or recovery operation. Retain, archive, or manually remove the quarantined tree
according to local retention policy after its evidence has been reviewed.

Input loading and validation occur before staging is allocated. When a
required convergence gate rejects a completed calculation, the raised Python
exception includes a note naming the public directory to which the failed
evidence tree was promoted.

## Single-date layout

`pyages run <config.yaml>` writes below:

```text
<results_root>/test_cases/<dataset.name>/
```

The complete layout is conditional on the `run` flags:

```text
<dataset.name>/
|-- concentrations.txt
|-- reachable_concentrations/                 # if enabled
|   |-- parameters.txt
|   `-- c_reach.txt
|-- Deterministic_Inversion/                  # if enabled
|   `-- inversion_result.json
|-- Metropolis_Hastings/                      # if enabled
|   |-- parameters_calibration.txt
|   |-- results_calibration.txt
|   |-- lpm_dist_calibrated.txt
|   |-- lpm_histo_calibrated_<parameter>.txt
|   |-- lpm_stats_calibrated.txt
|   |-- distributions.txt
|   `-- distributions_stats.txt
|-- forward_uncertainty_quantification/       # if enabled
|   |-- parameters_calibration.txt
|   |-- results_calibration.txt
|   |-- lpm_dist_calibrated.txt
|   |-- lpm_histo_calibrated_<parameter>.txt
|   |-- lpm_stats_calibrated.txt
|   |-- distributions.txt
|   `-- distributions_stats.txt
|-- objective_function_grid.txt               # if enabled
|-- 01_data_model_space.png                   # reachable + calibration
|-- 02_parameter_summary.png                  # at least one calibration
|-- 03_objective_summary.png                  # objective map enabled
`-- result_manifest.json                      # success or rejected convergence gate
```

`concentrations.txt` is always written. It is the normalized long-form
observation table used by the workflow and follows the schema in
{doc}`../user-guide/concentrations`. Its `error` column contains the effective
strictly positive uncertainties after zero placeholders have been resolved.

The `reachable_concentrations` directory contains:

- `parameters.txt`: key/value metadata (`date`, `lpm`, tracer names, and
  requested model count);
- `c_reach.txt`: the sampled reachable concentrations, with one column per
  tracer/date observation. Column keys use the lossless `tracer@date` form,
  for example `cfc11@2010.0`.

`objective_function_grid.txt` contains the sampled LPM parameters followed by
`half_log_chi_square`. That objective is
$0.5\log(\chi^2)$; it is not the `obj_function` value stored in calibration
sample tables. See {doc}`../scientific-methods` for the normative equations.

`Deterministic_Inversion/inversion_result.json` contains the selected parameter
mapping, residual records, all optimizer attempts, target fingerprint, and the
complete `ObjectiveSpec`. Its top-level scalar contract is:

| Field | Meaning |
|---|---|
| `parameters` | Selected values of the free calibration parameters |
| `fixed_parameters` | Validated values held constant during every forward evaluation |
| `objective_name` | Stable `<scale>_<loss>` identifier |
| `objective_value` | L1 sum or squared-L2 sum actually minimized |
| `loss`, `scale`, `relative_floor` | Complete deterministic residual specification |
| `chi_square` | Uncertainty-standardized squared residual sum at the selected solution |
| `normalized_residual_rms` | $\sqrt{\chi^2/n}$ without a degrees-of-freedom correction |
| `obj_function` | Compatibility alias for `normalized_residual_rms`, not an alias for `objective_value` |

The same scalar mapping is copied to
`result_manifest.json` under `details.deterministic_inversion`; the JSON result
itself is also included in the manifest artifact hashes. Objective choice does
not alter the Metropolis--Hastings target or its output schema.

## Temporal layout

`pyages run <config.yaml>` with `workflow.kind: temporal` writes below:

```text
<results_root>/<study_name>/<dataset_stem>/<mode>/
```

`span` creates one `span_full` case. `successive` creates one
`date_<decimal-year>` case per distinct observation date; the decimal point is
replaced by an underscore. The shortest round-trip decimal representation is
used, so distinct floating-point dates cannot be merged by fixed rounding.

```text
<mode>/
|-- concentrations.txt                         # effective normalized observations
|-- span_full/ or date_<year>/
|   |-- 00_observations_overview.png          # if any figures are enabled
|   `-- <lpm_type>/
|       |-- Deterministic_Inversion/           # deterministic enabled
|       |   `-- inversion_result.json
|       |-- forward_uncertainty_quantification/ # Simplex enabled
|       |   |-- calibration_target.json
|       |   `-- <Simplex/FUQ calibration tables>
|       |-- parameters_calibration.txt
|       |-- results_calibration.txt
|       |-- lpm_dist_calibrated.txt
|       |-- lpm_histo_calibrated_<parameter>.txt
|       |-- lpm_stats_calibrated.txt
|       |-- parameter_summary.png              # distributions enabled
|       |-- comp2D_*.png                        # optional concentration diagnostics
|       `-- Metropolis_Hastings/                # temporal figures enabled
|           |-- concentration_times.png
|           |-- concentrations_all_models.txt
|           |-- distributions.txt
|           `-- distributions_stats.txt
`-- result_manifest.json                       # success or rejected convergence gate
```

The root `concentrations.txt` contains the exact effective errors used by all
cases. The manifest belongs to the `<mode>` directory and covers every date/LPM
case below it. Deterministic and Simplex/FUQ outputs use explicit method
subdirectories. For backward compatibility, temporal MH calibration tables stay
directly in `<case>/<lpm>/`; this path difference is only a result-layout policy,
represented by the workflow's `ResultLayout`. This small value object states
the preparation directory and the destination and provenance policy of each
method; it does not execute a calibration. The path difference is therefore
not a separate calibration implementation. `figures.concentrations_2d` has an
effect only when `figures.distributions` is also true. The
`Metropolis_Hastings` presentation subdirectory is produced only when
`figures.temporal` is true; it is distinct from the LPM directory that holds the
MH calibration tables.

When pairwise concentration diagnostics are enabled for several methods, MH
keeps its historical figures at the LPM root and Simplex/FUQ writes its figures
inside `forward_uncertainty_quantification/`; one method therefore cannot
overwrite another method's diagnostics.

`Deterministic_Inversion/inversion_result.json` and temporal MH
`run_provenance.txt` record `target_sha256`. A temporal Simplex/FUQ directory
adds `calibration_target.json`, containing the same digest and complete target
signature. Equality of these digests proves that simultaneously selected
methods received the same ordered observations, tracer grids, LPM definition,
parameter bounds, and prior metadata. The case directory and LPM parent identify
the temporal mode/case and model without duplicating them in every sample row.

## MH chain artifacts

```{note}
In PyAges 1.0.2, one-chain and multi-chain runs use the same auditable layout.
The standard root posterior files remain available for one chain, so downstream
readers do not need to open the chain subdirectory.
```

The MH calibration directory keeps every production chain separate before any
multi-chain pooling. For a single-date run this is
the existing `Metropolis_Hastings/` directory; for a temporal run it is the
LPM directory shown above.

```text
<mh_calibration_directory>/
|-- parameters_calibration.txt
|-- results_calibration.txt
|-- run_provenance.txt
|-- mcmc_diagnostics.tsv
|-- proposal_covariance.tsv                    # proposal tuning enabled
|-- chains/
|   |-- chain_001/
|   |   |-- chain_metadata.txt
|   |   `-- lpm_dist_calibrated.txt
|   `-- chain_<N>/...
|-- pilot/                                     # proposal tuning enabled; technical label
|   |-- pilot_metadata.txt
|   `-- chain_<N>_samples.tsv                  # save_samples: true only
|-- lpm_dist_calibrated.txt                    # pooled only after the gate
|-- lpm_histo_calibrated_<parameter>.txt       # pooled only after the gate
`-- lpm_stats_calibrated.txt                   # pooled only after the gate
```

The individual chain tables are written even when convergence qualification
fails or a diagnostic cannot be calculated. With
`diagnostics.require_convergence: true`, a failed or unavailable gate prevents
the pooled root tables and stops the workflow, so no successful result manifest
is written. Instead, the workflow writes a failure manifest with hashes of the
preserved evidence and the `MHConvergenceError` message. With
`require_convergence: false`, the root tables are exploratory pooled output and
`results_calibration.txt` records their qualification status and any diagnostic
error message; the workflow manifest is then complete.

`qualification_status` has exactly these meanings:

| Value | Meaning and pooling consequence |
|---|---|
| `not_applicable` | The run contains one chain, so inter-chain diagnostics cannot be calculated; the sole chain is the root posterior. |
| `qualified` | All applicable diagnostic rows pass; qualified root pooling is allowed. |
| `not_qualified` | Diagnostics exist but at least one applicable row fails; pooling is blocked unless `require_convergence: false` explicitly selects exploratory output. |
| `diagnostics_unavailable` | No complete diagnostic table could be calculated; the reason is stored in `diagnostics_message`, and qualified pooling is impossible. |

### Adaptive-tempering fallback artifacts

If the disabled-by-default tempered fallback is enabled and ordinary MH fails
its required gate, PyAges first writes a complete copy of that rejected attempt
under `ordinary_mh_failed/`. The managed files at the MH root are then replaced
by the adaptive-parallel-tempering attempt. Its `chains/chain_<N>/` tables are
the retained temperature-one chains; hotter auxiliary chains never appear in
the canonical posterior tables.

The root `parameters_calibration.txt` records
`method: Adaptive_Parallel_Tempering`, the configured temperature count and
maximum temperature, and the pyPESTO backend version. The nested ordinary
record keeps its own configuration, seeds, chain metadata, and diagnostics.
Root posterior tables are still written only if the fallback cold chains pass
the same configured gate. If they fail, both attempts remain as evidence and
the workflow terminates with `MHConvergenceError`.

Every tempered `chain_metadata.txt` records the initial and final temperature
ladders, exchange rates by adjacent-temperature edge, proposal acceptance by
temperature, cold and hot visits by replica, completed cold-to-hot-to-cold
round trips, and target evaluations by temperature. Vector fields carry a
`_json` suffix and contain strict JSON arrays inside the existing scalar
key/value format. `results_calibration.txt` additionally records
`tempering_minimum_swap_acceptance_rate`, `tempering_round_trips_total`, and
`tempering_ensembles_without_round_trip` across all independent ensembles.
These auxiliary diagnostics characterize whether tempering actually moved
information through the ladder; they do not alter cold-chain R-hat/ESS
qualification.

The transport counters cover all tempered transitions, including burn-in and
temperature adaptation. Arrays are ordered cold-to-hot. For tempered chains,
the generic `acceptance_rate` is the rate at which the cold state changed due
to either a local proposal or an exchange; the temperature-specific proposal
field separates local proposal acceptance from swaps.

The fallback may use `tempered_fallback/ensemble_<N>/` as isolated runtime
directories while constructing fresh calibration problems. Those directories
are not posterior evidence; use the canonical root cold-chain tables and the
nested `ordinary_mh_failed/` record. The decision path and a complete tree are
shown in {doc}`../user-guide/mcmc-strategies`.

The generic gate covers a strict R-hat limit, minimum bulk/tail ESS, and a
finite MCSE. It does not impose an acceptance interval, relative-MCSE limit,
residual criterion, parameter-recovery criterion, or model-adequacy decision.
Those checks must be registered by a case-specific scientific protocol.

`run_provenance.txt` is a key/value table containing the realized run seed plus
the distinct initialization, proposal-tuning, and production seed for every
chain. Each `chain_metadata.txt` records its production seed, initial parameter
values, retained-row count, `acceptance_rate`, `runtime_seconds`, and exact
`target_evaluations` count. The run summary separates proposal tuning, production, and
total target-evaluation counts so efficiency comparisons can include tuning
cost. The
parameter table uses `nsteps`, `thinning`, `burn_in`, and `pilot_burn_in`.
For `multiple_step_sizes`, each chain metadata file also records the step-size
multiplier, attempt count, acceptance count, and acceptance rate of every
component.
For a transformed proposal, `transform_coordinate_rejections` counts draws
outside the open interval representable in physical floating-point values;
these draws are rejected without clipping or evaluating the forward model.

`proposal_covariance.tsv` is a square labeled matrix in the squared configured
proposal coordinates: physical parameter units for `physical`, dimensionless
logit units for `bounded_logit`. It is the regularized, pooled within-chain
covariance learned from all tuning chains; the multiplier recorded in
`parameters_calibration.txt` scales its standard deviations for production.
That file also records `proposal_strategy`, `proposal_coordinates`, and any
`step_size_multipliers` and `step_size_probabilities`.
Result files retain `pilot/`, `pilot_metadata.txt`, and `pilot_*` fields as
stable technical labels for this proposal-tuning phase. Here, `pilot` never
means a posterior chain. `pilot_metadata.txt` records initial and final tuning
states, acceptance fractions, retained counts, per-chain runtimes,
target-evaluation counts, and the realized multiplier.
`results_calibration.txt` distinguishes summed proposal-tuning and production runtimes
and also reports their total.
Optional tuning sample tables contain parameters only and never contribute rows
to the posterior files.

`mcmc_diagnostics.tsv` contains one row for every monitored model parameter or
derived LPM quantity:

| Column | Meaning |
|---|---|
| `parameter` | Parameter or derived-quantity name |
| `rhat` | Larger of rank-normalized and folded rank-normalized split-$\hat R$ across production chains |
| `bulk_ess` | Bulk effective sample size across production chains |
| `tail_ess` | Smaller effective sample size for the empirical 5% and 95% quantile indicators |
| `mcse_mean` | Monte Carlo standard error of the posterior mean |
| `posterior_sd` | Standard deviation over retained production draws |
| `included_in_qualification` | Whether this row contributes to the ensemble gate; false for a derived quantity that is constant across all retained production draws |
| `qualified` | Whether this row passes every configured gate |

Native sampled parameters always contribute to qualification. Non-constant
derived LPM quantities also contribute, while a derived quantity that is
constant across all retained production draws is reported for completeness but
cannot supply a meaningful R-hat or ESS and therefore does not make
qualification impossible.

A reproducible pandas/Matplotlib trace-reading example is in
{doc}`../user-guide/multichain-mh`. Trace plots use the separate chain tables,
never the pooled root table.

## Calibration table schemas

The same calibration files are used by both workflows.

### `parameters_calibration.txt`

A headerless two-column key/value table containing the resolved algorithm
configuration. Metropolis-Hastings records the transition count, burn-in,
thinning, derived retained-sample count, proposal, seed, initialization source,
and resolved prior metadata.
Simplex/FUQ records the method, tolerances, initialization count and seeds, and
the uncertainty sample count where applicable. Values that are lists or
mappings use their Python text representation. When parameters are fixed for
calibration, both methods record one `fixed_parameter_<name>` entry per fixed
value. Fixed parameters are target provenance, not posterior samples.

### `results_calibration.txt`

A headerless two-column key/value table. Simplex/FUQ writes `runtime_seconds` plus
aggregate optimizer run, iteration, evaluation, and convergence fields.

For every managed MH run this file additionally records
`qualification_status`, `diagnostics_message`, `chain_count`, retained counts,
whether pooling was written, `mean_acceptance_rate`,
`minimum_acceptance_rate`, `maximum_acceptance_rate`, summed proposal-tuning and
production runtimes, `total_runtime_seconds`, and failed diagnostic counts.
Summed sampler runtimes do not prove wall-clock parallelism.

### `lpm_dist_calibrated.txt`

One row per retained joint sample. Columns appear in this order:

1. a serialized row index;
2. free model parameters in their relative order from `params.yaml`; fixed
   calibration parameters are omitted;
3. `obj_function`, equal to $\sqrt{\chi^2/n}$;
4. modeled concentration columns named by tracer and observation date;
5. optional derived columns such as `param_in_bounds`, `mean`, `std`, `p10`,
   `p25`, `p50`, `p75`, and `p90`.

Rows are joint samples: parameter and concentration values from different rows
must never be recombined. The corresponding fixed values remain available in
`parameters_calibration.txt` and the calibration target identity.

Modeled concentration columns are fitted latent responses for each retained
parameter row. They contain no newly simulated observation error and are not
posterior predictive draws. When compared with observations used by the same
likelihood, the comparison is in-sample.

### `lpm_histo_calibrated_<parameter>.txt`

One file per model parameter, with columns:

| Column | Meaning |
|---|---|
| `val` | Left edge of the histogram bin |
| `hist` | Probability-density value returned by `numpy.histogram(..., density=True)` |

The number of rows is the histogram bin count, currently 100. Consumers should
use the column names rather than depending on that implementation default.

### `lpm_stats_calibrated.txt`

Descriptive statistics produced by `pandas.DataFrame.describe()`. The first
column contains statistic labels (`count`, `mean`, `std`, `min`, `25%`, `50%`,
`75%`, and `max`); the other columns are the numeric sample-table columns.

### Chronicle and distribution tables

| File | Schema |
|---|---|
| `concentrations_all_models.txt` | `date`, followed by `<tracer>_<model-id>` columns for selected joint samples |
| `distributions.txt` | age `t` from 0 to 70 years, followed by one `p<sample-row>` PDF column per selected sample |
| `distributions_stats.txt` | `mean`, `std`, `p10`, `p25`, `p50`, `p75`, and `p90` for each selected sample |

The finite-width PDFs used for Dirac models in `distributions.txt` are plotting
approximations. Scientific convolution evaluates the corresponding point
masses exactly.

## `result_manifest.json` schema 2

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | integer | Result-layout schema; currently `2` |
| `status` | string | `complete` after success, or `failed` after rejection by a required multi-chain convergence gate |
| `run_id` | string | UUID identifying this run from staging through terminal promotion |
| `started_at_utc` | string | ISO 8601 staging-start time with UTC offset |
| `created_at_utc` | string | ISO 8601 terminal-manifest creation time with UTC offset |
| `pyages_version` | string | Installed PyAges version |
| `workflow` | string | `single_date` or `temporal` |
| `command` | array of strings | Process argument vector used for the run |
| `configuration` | object | Portable configuration path and SHA-256 digest |
| `inputs` | array of objects | Portable observation, selected LPM-resource, and tracer-resource paths with SHA-256 digests |
| `environment` | object | Python implementation, version, platform, and selected dependency versions |
| `package` | object | Distribution name/version, metadata digest, source kind, and `direct_url.json`/`RECORD` evidence when available |
| `repository` | object | Git evidence only when the imported PyAges file is tracked by that worktree; otherwise neutral fields |
| `artifacts_sha256` | object | Relative artifact path to SHA-256 digest for this run only; excludes its journal and manifest |
| `details` | object | Workflow-specific selection metadata |
| `failure` | object, optional | Exception `type` and `message`; present only when `status` is `failed` |

For `single_date`, `details` records the dataset, configured dataset year, LPM,
and completed calibration methods. If Simplex completes before an MH gate
rejects the chains, it remains listed as completed; the failed gate separately
records MH in `calibrations_attempted`. For `temporal`, details record the
dataset, mode, LPM list, and case directories entered before the terminal state.
If deterministic inversion or Simplex/FUQ completed in the current case before
an MH gate failed, `calibrations_completed_before_failure` preserves those typed
method results and `calibrations_attempted` identifies MH separately.

A failure manifest is evidence that the configured qualification gate rejected
the preserved chains; it is not a successful result marker. Configuration,
input, environment, repository, and artifact hashes follow the same contract
for both terminal statuses.

The manifest fingerprints the selected direct dependencies, but it is not a
complete package lock. Recreate a qualified environment from the versioned
constraint or environment file, then use the hashes to verify the exact inputs
and artifacts. Repository fields are neutral when Git cannot establish that
the executed package source belongs to the discovered worktree; in that case,
use the `package` evidence and preserve the original wheel as well.

Incompatible changes to these documented table or manifest contracts require
the compatibility treatment described in {doc}`public-api`.
