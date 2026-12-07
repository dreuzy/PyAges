:orphan:

# GLACPAS1-05__L647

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
| mean_age | [0.01, 100] | 12.27451 | 12.61322 | 12.61323 | 12.64963 | [12.04514, 13.28544] | 0.04903 |
| model_parameter_1 | [1e-06, 10] | 0.02821 | 0.04907 | 0.04907 | 0.05766 | [0.02585, 0.09884] | 0.63297 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.79937 | 0.47994 | 4.79937 | 4.76494 | 4.79937 | 4.79937 | -4.3312e-09 |
| SF6 | 5.01096 | 1.00219 | 5.01096 | 5.08082 | 5.01096 | 5.01096 | 1.8736e-06 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.1117 |
| Relative L1 at L1 optimum (%) | 3.7515e-05 |
| Relative L1 at chi-square optimum (%) | 1.0629e-06 |
| Published chi-square | 0.01001 |
| Chi-square at L1 optimum | 3.5104e-12 |
| Chi-square at chi-square optimum | 2.4588e-15 |
| L1 optimum distance from published point | 0.00281 |
| Chi-square optimum distance from published point | 0.00281 |
| Distance between deterministic optima | 6.5362e-08 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.03469 |
| Minimum bulk ESS | 321.63565 |
| Minimum tail ESS | 229.0385 |
| Mean acceptance rate | 0.5715 |
| Minimum sampled relative L1 (%) | 0.0579 |
| Maximum absolute parameter correlation | 0.96667 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 12.64963 | [12.04514, 13.28544] | 0.04903 |
| std | 4.30878 | [2.78264, 5.79039] | 0.34903 |
| p10 | 7.85813 | [6.72843, 9.06534] | 0.14869 |
| p25 | 9.61926 | [8.68454, 10.42052] | 0.09023 |
| p50 | 11.9336 | [11.3511, 12.46204] | 0.04655 |
| p75 | 14.99598 | [13.80929, 16.06509] | 0.07521 |
| p90 | 18.39261 | [15.92089, 20.80228] | 0.1327 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
