:orphan:

# PDBRPAS1-56__L630

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 30.50646 | 30.50648 | 30.72743 | 61.05563 | [43.88358, 80.69177] | 0.30143 |
| model_parameter_1 | [1e-06, 10] | 0.02314 | 0.02641 | 0.02497 | 0.81497 | [0.19044, 3.35174] | 1.93954 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.55799 | 0.4558 | 4.558 | 4.4372 | 4.55799 | 4.55799 | -1.21e-07 |
| 14C | 123.3046 | 24.66092 | 123.3046 | 122.91576 | 123.04069 | 123.30471 | -0.0107 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.96557 |
| Relative L1 at L1 optimum (%) | 0.21403 |
| Relative L1 at chi-square optimum (%) | 9.4516e-05 |
| Published chi-square | 0.07049 |
| Chi-square at L1 optimum | 0.00011452 |
| Chi-square at chi-square optimum | 2.032e-11 |
| L1 optimum distance from published point | 0.00023125 |
| Chi-square optimum distance from published point | 0.00157 |
| Distance between deterministic optima | 0.00157 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02713 |
| Minimum bulk ESS | 216.65093 |
| Minimum tail ESS | 105.54987 |
| Mean acceptance rate | 0.37293 |
| Minimum sampled relative L1 (%) | 1.79965 |
| Maximum absolute parameter correlation | 0.68938 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 61.05563 | [43.88358, 80.69177] | 0.30143 |
| std | 71.26199 | [43.06094, 207.39571] | 1.15303 |
| p10 | 8.93367 | [3.99521, 19.61995] | 0.87449 |
| p25 | 15.15477 | [7.66282, 29.06243] | 0.70604 |
| p50 | 27.33424 | [19.02556, 47.16505] | 0.51473 |
| p75 | 62.48058 | [46.69911, 84.16646] | 0.29983 |
| p90 | 135.02931 | [99.3556, 183.22045] | 0.31054 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
