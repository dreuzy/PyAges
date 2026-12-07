:orphan:

# GLACPAS1-59__L671

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.11562 | 10.51102 | 10.51097 | 10.55211 | [10.05753, 11.20894] | 0.05456 |
| model_parameter_1 | [1e-06, 10] | 0.02071 | 0.06045 | 0.06044 | 0.06547 | [0.01931, 0.12485] | 0.80593 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.52351 | 0.55235 | 5.52351 | 5.49664 | 5.52351 | 5.52351 | -7.5382e-09 |
| SF6 | 5.36504 | 1.07301 | 5.36504 | 5.43819 | 5.36503 | 5.36504 | -9.6968e-06 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.84977 |
| Relative L1 at L1 optimum (%) | 0.00019401 |
| Relative L1 at chi-square optimum (%) | 1.208e-06 |
| Published chi-square | 0.00701 |
| Chi-square at L1 optimum | 9.4028e-11 |
| Chi-square at chi-square optimum | 2.9459e-15 |
| L1 optimum distance from published point | 0.00396 |
| Chi-square optimum distance from published point | 0.00396 |
| Distance between deterministic optima | 4.0666e-07 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 7000 |
| Retained draws represented here | 33606 |
| Maximum R-hat | 1.00879 |
| Minimum bulk ESS | 1205.02999 |
| Minimum tail ESS | 984.49696 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.02792 |
| Maximum absolute parameter correlation | 0.9517 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.55211 | [10.05753, 11.20894] | 0.05456 |
| std | 3.84194 | [2.01364, 5.5304] | 0.45768 |
| p10 | 6.33398 | [5.35341, 7.84662] | 0.19681 |
| p25 | 7.84581 | [7.02248, 8.89985] | 0.11964 |
| p50 | 9.92912 | [9.42811, 10.39585] | 0.04873 |
| p75 | 12.58708 | [11.33265, 13.69964] | 0.09402 |
| p90 | 15.62779 | [12.81776, 18.306] | 0.17559 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
