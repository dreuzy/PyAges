:orphan:

# GLACPAS1-61__L672

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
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
| mean_age | [0.01, 100] | 18.66733 | 19.0473 | 19.0473 | 19.04673 | [18.40789, 19.69946] | 0.03391 |
| model_parameter_1 | [1e-06, 10] | 0.53056 | 0.5075 | 0.5075 | 0.51179 | [0.41592, 0.6233] | 0.2026 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.83072 | 0.58307 | 5.83072 | 5.74305 | 5.83072 | 5.83072 | 1.5992e-09 |
| SF6 | 3.79802 | 0.7596 | 3.79802 | 3.84778 | 3.79802 | 3.79802 | 6.3251e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.81379 |
| Relative L1 at L1 optimum (%) | 1.7257e-08 |
| Relative L1 at chi-square optimum (%) | 3.3741e-07 |
| Published chi-square | 0.0269 |
| Chi-square at L1 optimum | 2.5614e-18 |
| Chi-square at chi-square optimum | 2.2936e-16 |
| L1 optimum distance from published point | 0.00314 |
| Chi-square optimum distance from published point | 0.00314 |
| Distance between deterministic optima | 5.7822e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00677 |
| Minimum bulk ESS | 1376.61031 |
| Minimum tail ESS | 1597.44001 |
| Mean acceptance rate | 0.10607 |
| Minimum sampled relative L1 (%) | 0.12131 |
| Maximum absolute parameter correlation | 0.00026811 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 19.04673 | [18.40789, 19.69946] | 0.03391 |
| std | 12.58599 | [11.68542, 13.47803] | 0.07121 |
| p10 | 7.77614 | [6.92951, 8.62255] | 0.10886 |
| p25 | 10.0744 | [9.35974, 10.7945] | 0.07121 |
| p50 | 15.1886 | [14.62041, 15.74947] | 0.03717 |
| p75 | 23.90133 | [23.06303, 24.77939] | 0.03591 |
| p90 | 35.40122 | [33.92333, 36.96663] | 0.04298 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
