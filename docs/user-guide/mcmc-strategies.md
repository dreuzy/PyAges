# Choosing and rescuing an MCMC run

This page is the operational decision guide for PyAges MCMC. It explains which
control to change for a particular symptom, in which order to change it, and
what the optional, explicitly enabled fallback does. The complete YAML field
reference is in {ref}`one-to-many-chain-mh-configuration`; equations and
diagnostic definitions are in {doc}`../science/inference`.

The central rule is: change a sampler control only after identifying the
failure it is intended to address. A longer run, a different proposal, and
parallel tempering solve different problems. None of them repairs an
inappropriate LPM, tracer history, uncertainty model, prior, or calibration
range.

## Use the least complex adequate route

Start a new case with at least four dispersed chains, `thinning: 1`, required
diagnostics, and proposal tuning. Keep the reviewed diagnostic gates fixed
while comparing alternatives.

| Observed symptom | First action | Escalation if the symptom persists | What not to infer |
| --- | --- | --- | --- |
| ESS threshold is impossible before the run starts | Increase `nsteps` or reduce `thinning` | Recheck the retained-draw calculation | This is a schedule error, not evidence about the posterior. |
| Starts are invalid, identical, or implausibly concentrated | Use `bounds_stratified`, or `prior_sample` with an active reviewed prior | Use explicit dispersed starts for a predeclared sensitivity test | Initialization diversity does not change the posterior target. |
| R-hat is acceptable but bulk or tail ESS is low | Increase `nsteps`; retain every draw | Review traces and proposal acceptance, then tune the proposal | Thinning cannot create information. |
| Parameters move together and a componentwise chain crawls | Enable `proposal_tuning` | Increase tuning length if its covariance is unstable | The learned covariance is a movement aid, not a prior. |
| Chains repeatedly approach defensible finite bounds | Try `proposal.coordinates: bounded_logit` | Review boundary traces and sensitivity to the bounds | A transform cannot make an arbitrary bound scientific. |
| A connected posterior has both narrow and broad regions | Try `proposal.strategy: multiple_step_sizes` | Adjust the fixed multiplier mixture in a qualified benchmark | Several step sizes do not exchange information between chains. |
| Dispersed chains remain in separated modes | Enable the tempered fallback | Increase the tempered sample budget or qualify another multimodal method | Parallel tempering is a rescue attempt, not a convergence guarantee. |
| All chains mix but residuals or recovered parameters are unacceptable | Revisit the scientific model and data | Compare LPMs, priors, histories, and uncertainty assumptions | Sampler convergence is not model adequacy. |
| Diagnostics are unavailable | Inspect the recorded message and chain tables | Fix non-finite values or retain enough draws | Disabling the gate does not create valid diagnostics. |
| An isolated candidate raises `ConvolutionError` | Diagnose the numerical regime first | Set a small `max_convolution_error_rejections` budget only when rejection is scientifically justified | A rejection budget is not a convergence mechanism. |

Change one class of control at a time and preserve every configuration, seed,
chain table, and diagnostic table. Otherwise an apparent improvement cannot be
attributed to a specific change.

## Know what each modification changes

### Initialization and burn-in

`bounds_stratified` is the normal multi-chain start: it disperses chains across
the finite calibration ranges, or across effective marginal prior mass when a
prior is active. `prior_sample` is available only with `prior_option: true`.
Use `explicit` starts for a reproducible, predeclared sensitivity analysis, not
to place every chain near a preferred answer.

Burn-in removes early transitions before diagnostics and summaries. Increase
it when traces show a genuine stabilization phase, while also increasing
`nsteps` enough to preserve the required retained sample. More burn-in cannot
repair poor stationary mixing and directly reduces ESS opportunity.

### Proposal tuning

`proposal_tuning` runs preliminary chains, centers them separately, learns one
regularized pooled within-chain covariance, and freezes it before production.
Its draws never enter the posterior. Use it when parameter scales or
correlations make the default componentwise proposal inefficient.

### Bounded-logit coordinates

`bounded_logit` maps every finite open calibration interval to an unbounded
coordinate and applies the exact Hastings correction. It can reduce wasted
out-of-range proposals near a boundary while preserving the physical target.
It requires proposal tuning and strictly interior starts. It is inappropriate
when the real problem is an unjustified or overly narrow calibration range.

### Multiple step sizes

`multiple_step_sizes` randomly selects one of several fixed multipliers for
each correlated proposal. Small moves can explore narrow local structure and
occasional large moves can traverse a wider connected region. The mixture is
fixed before production and requires proposal tuning. It is not DREAM, does
not use differences between chains, and should not be expected to cross a
deeply separated mode by itself.

### More transitions and more chains

More transitions directly increase the opportunity to accumulate ESS. More
independent chains improve detection of different modes and initialization
sensitivity, but the current runner executes them sequentially. Neither change
fixes a proposal that almost never moves. For diagnostic work, keep
`thinning: 1` unless storage has been shown to be the limiting resource.

### Controlled numerical rejection

`max_convolution_error_rejections` defaults to zero, so a forward-model error
fails fast. A positive value lets a chain reject a limited number of isolated
candidate proposals that raise `ConvolutionError`, while recording the count.
It does not protect an invalid initial state and exceeding the budget aborts
the chain. Enable it only after identifying a defensible numerical boundary;
never use it to hide a systematically invalid parameter region.

### Priors, bounds, and diagnostic gates

Changing a prior or calibration range changes the scientific target and is not
a sampler tuning operation. Changing R-hat or ESS thresholds changes the
qualification decision and is not a convergence improvement. Treat either as
a separately justified sensitivity analysis and keep the original result.

## Explicitly enable the tempered fallback

(mcmc-tempered-fallback-example)=
Installing pyPESTO does not activate this path. Set
`tempered_fallback.enabled: true` explicitly to opt in. Once enabled, only the
transition from a failed ordinary MH run to the fallback is automatic.

The following complete MH block keeps ordinary MH as the primary calculation
and enables one fallback attempt:

```yaml
calibration:
  metropolis_hastings:
    nsteps: 5000
    burn_in: 0.2
    thinning: 1
    chains: 4
    seed: 12345
    initialization:
      strategy: bounds_stratified
    proposal_tuning:
      enabled: true
      nsteps: 2000
      burn_in: 0.5
      relative_ridge: 1.0e-6
      proposal_multiplier: auto
    proposal:
      strategy: single_step_size
      coordinates: physical
    diagnostics:
      max_rhat: 1.01
      min_bulk_ess: 300
      min_tail_ess: 300
      require_convergence: true
    tempered_fallback:
      enabled: true
      temperatures: 6
      samples: 2000
      burn_in: 0.2
      thinning: 1
      max_temperature: 100.0
```

Install the optional backend before launching a run that may need the
fallback:

```bash
python -m pip install "pyages[tempering]"
```

For a qualified source checkout, keep the project constraints and install the
development tools needed by the tests:

```bash
python -m pip install -c install/constraints.txt -e ".[dev,tempering]"
```

The normal PyAges installation has no pyPESTO dependency. Importing PyAges and
running successful ordinary MH therefore do not load the optional backend. If
the fallback is reached without it, the workflow fails with an installation
instruction and keeps the failed ordinary result. The same preservation rule
applies when the installed backend is outside the qualified pyPESTO 0.8 series
or no longer exposes the sampler hooks used for the recorded transport
diagnostics; PyAges checks both before starting an ensemble.

## Understand exactly when it runs

The workflow follows one fixed route:

1. Run ordinary MH, including any requested proposal tuning.
2. Calculate and serialize the ordinary cold-chain diagnostics.
3. If ordinary MH qualifies, return it immediately and never import pyPESTO.
4. If it fails and `tempered_fallback.enabled` is false, preserve the chains
   and raise `MHConvergenceError`.
5. If it fails and the fallback is enabled, copy the rejected result to
   `ordinary_mh_failed/` and run one tempered ensemble per configured ordinary
   chain.
6. Diagnose one temperature-one (cold) chain from each ensemble with the same
   R-hat and ESS gates. Hot chains are never pooled into the posterior.
7. Publish the fallback posterior only if those cold chains qualify. If they do
   not, preserve both attempts and fail the workflow.

The generic fallback is a one-shot calculation: it does not checkpoint or
resume an interrupted tempered ensemble. Relaunching the workflow starts a new
ordinary MH attempt and, if it still fails, reruns every tempered ensemble.
PyAges removes the managed `ordinary_mh_failed/` and `tempered_fallback/`
namespaces at the start of that relaunch so stale evidence cannot be confused
with the current attempt. The maintained 233-case qualification campaign has
its own case- and ensemble-level resume protocol; that research script does not
change the generic workflow contract.

The fallback is accepted only with at least two ensembles and
`diagnostics.require_convergence: true`. Configuration validation also rejects
a tempered schedule that cannot retain eight cold draws per ensemble or cannot
possibly reach the requested ESS.

Each ensemble starts from the terminal state of the corresponding failed
ordinary chain. Its adaptive Metropolis covariance starts from the frozen
ordinary tuning covariance when available, otherwise from the ordinary
production chains. pyPESTO runs several temperatures inside that ensemble and
attempts exchanges between neighbouring temperatures. Hot states explore a
flattened target more freely; accepted exchanges can bring that exploration
back to the cold chain. The temperature ladder adapts during this rescue run.
The target fingerprint must remain identical to the ordinary run.

`temperatures` controls the number of chains inside each ensemble, while
`chains` remains the number of independent cold ensembles used for
diagnostics. Approximate tempered transition count is therefore
`chains * temperatures * samples`, in addition to the complete ordinary run.
`max_temperature` is the hottest initial ladder endpoint, not a convergence
tolerance. The defaults are starting values that require representative-case
qualification; increasing temperature without examining exchanges and cold
traces is not a general remedy.

## Read a fallback result

After the fallback is triggered, the main MH directory describes the fallback
attempt and records `method: Adaptive_Parallel_Tempering`. Its canonical
`chains/chain_<N>/` tables are the retained cold chains. The rejected ordinary
attempt is a complete nested managed result:

```text
Metropolis_Hastings/
|-- parameters_calibration.txt
|-- results_calibration.txt
|-- run_provenance.txt
|-- mcmc_diagnostics.tsv
|-- chains/                              # tempered cold chains
|-- ordinary_mh_failed/
|   |-- parameters_calibration.txt
|   |-- results_calibration.txt
|   |-- run_provenance.txt
|   |-- mcmc_diagnostics.tsv
|   `-- chains/                          # rejected ordinary chains
`-- lpm_dist_calibrated.txt              # only when fallback qualifies
```

Compare both diagnostic tables and trace sets. A successful fallback shows
that the tempered cold ensembles passed the configured numerical gates; it
does not prove that every mode was found or that the groundwater model is
adequate.

Each tempered `chains/chain_<N>/chain_metadata.txt` also records diagnostics
of the auxiliary ensemble. Vector-valued diagnostics use strict JSON arrays so
they remain machine-readable in the two-column metadata format:

| Field | What to inspect |
|---|---|
| `final_temperatures_json` | The adapted ladder at the end of the ensemble. |
| `swap_acceptance_rate_by_edge_json` | Exchange rate between every adjacent pair; a value near zero identifies a ladder bottleneck. |
| `round_trips_by_replica_json` | Completed cold-to-hot-to-cold traversals for every replica. |
| `cold_visits_by_replica_json`, `hot_visits_by_replica_json` | Whether movement through the ladder involved several replicas rather than one trapped trajectory. |
| `proposal_acceptance_rate_by_temperature_json` | Adaptive-Metropolis proposal acceptance at every temperature. |
| `backend_target_evaluations_by_temperature_json` | Backend target cost by temperature, before cold-table materialization. |

`results_calibration.txt` aggregates the minimum exchange rate, total round
trips, and number of ensembles with no round trip. These are interpretation
aids, not additional automatic qualification gates. In particular, zero round
trips in a short run warns that the advertised hot exploration did not
complete a full return; a positive count does not prove exhaustive mode
discovery.

Transport diagnostics cover the complete tempered ensemble, including its
burn-in/adaptation interval. The generic `acceptance_rate` and
`cold_state_change_rate` count any change of the cold state, whether caused by
a local proposal or an accepted exchange; use
`proposal_acceptance_rate_by_temperature_json` to inspect local proposals
alone. Temperature-indexed arrays are ordered from the cold chain to the
hottest chain, and edge arrays follow the same adjacent order.

## Run the maintained fallback tests

The first test exercises the automatic decision without installing pyPESTO:

```bash
python -m pytest -q tests/workflows/test_runtime_mh.py -k "tempered_fallback"
```

It proves the routing properties independently of the optional dependency: a
failed ordinary run is copied to `ordinary_mh_failed/` before the fallback
result replaces the root artifacts, a missing backend leaves both ordinary
copies intact, stale fallback namespaces are removed on relaunch, and a
qualified ordinary run never calls the optional backend. These fast tests
exist because fallback routing and posterior sampling are separate risks.

The second test calls the real optional backend:

```bash
python -m pip install -c install/constraints.txt -e ".[dev,tempering]"
python -m pytest -q tests/calibration/test_mh_tempered.py::test_tempered_fallback_runs_cold_chains_with_optional_backend
```

This intentionally small deterministic test creates a one-parameter synthetic
target, forces the ordinary attempt to miss an impractically strict R-hat gate,
runs two temperatures in two independent ensembles, checks the retained cold
chain tables, exchange and replica-flow diagnostics, backend metadata, and
serialized result. It also replays the same seed exactly, checks restoration of
NumPy's global random state, and rejects a changed empirical-prior fingerprint
before sampling. It tests that the integration works; its 20 transitions are
deliberately too short to constitute scientific convergence evidence.

CI repeats this real-backend contract on Python 3.12, 3.13, and 3.14 on Linux,
and on Python 3.12 on Windows. The backend still uses NumPy's legacy global
random stream internally; PyAges serializes that small seeded region within a
process and restores the caller's state afterwards.

For a publishable case, rerun the case-specific qualification with a realistic
budget and archive both successful and unsuccessful comparisons. The small CI
test must never be cited as evidence that tempering rescues a particular field
case.

## Know what remains manual

PyAges currently performs at most one automatic fallback attempt. It does not:

- lower diagnostic thresholds or switch `require_convergence` off;
- lengthen either run automatically;
- retry different temperature counts or ladder endpoints;
- choose `bounded_logit` or `multiple_step_sizes` from acceptance rates;
- run DREAM or combine ordinary and tempered samples;
- decide that a scientifically inadequate model is acceptable.

These omissions are deliberate. An automatic escalation policy would need a
predeclared resource ceiling, deterministic retry sequence, stopping rule, and
archived comparison protocol. Until those rules are qualified, select the
primary proposal deliberately and treat the single tempered fallback as an
opt-in safety net.
