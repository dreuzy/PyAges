:orphan:

# GLACPAS1-20__L655

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6 |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.66118 | 11.68009 | 11.66023 | 23.84148 | [12.60114, 32.24766] | 0.41202 |
| model_parameter_1 | [1e-06, 10] | 0.5742 | 0.65967 | 0.60776 | 6.86205 | [2.54238, 9.36942] | 0.49745 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.23511 | 0.62351 | 6.48611 | 6.42307 | 6.51783 | 6.46295 | 0.45343 |
| 3He(trit) | 15.58895 | 3.11779 | 15.13774 | 14.9014 | 15.58895 | 15.18291 | -1.3462e-09 |
| SF6 | 6.60272 | 1.32054 | 5.49434 | 5.57362 | 5.61997 | 5.59364 | -0.7442 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 23.01106 |
| Relative L1 at L1 optimum (%) | 19.4183 |
| Relative L1 at chi-square optimum (%) | 21.54156 |
| Published chi-square | 0.74682 |
| Chi-square at L1 optimum | 0.75943 |
| Chi-square at chi-square optimum | 0.7344 |
| L1 optimum distance from published point | 0.00605 |
| Chi-square optimum distance from published point | 0.00237 |
| Distance between deterministic optima | 0.00367 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01377 |
| Minimum bulk ESS | 882.34237 |
| Minimum tail ESS | 376.30226 |
| Mean acceptance rate | 0.66347 |
| Minimum sampled relative L1 (%) | 19.58525 |
| Maximum absolute parameter correlation | 0.97527 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23.84148 | [12.60114, 32.24766] | 0.41202 |
| std | 88.68015 | [28.28536, 139.40032] | 0.62649 |
| p10 | 0.63355 | [0.59251, 0.83009] | 0.1875 |
| p25 | 1.25388 | [1.17628, 1.57173] | 0.15769 |
| p50 | 3.36386 | [3.16114, 3.83691] | 0.10045 |
| p75 | 11.85917 | [10.88929, 12.94252] | 0.08657 |
| p90 | 45.30802 | [30.00898, 54.18724] | 0.26682 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
