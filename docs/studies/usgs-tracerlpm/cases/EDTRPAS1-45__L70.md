:orphan:

# EDTRPAS1-45__L70

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | EDCBPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.35639 | 11.84428 | 11.81406 | 24.53293 | [11.48966, 61.58073] | 1.02089 |
| model_parameter_1 | [1e-06, 10] | 0.30483 | 0.33997 | 0.33856 | 2.72091 | [0.29418, 8.67486] | 1.54005 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.53605 | 0.01536 | 1.53605 | 1.52958 | 1.53605 | 1.53605 | -1.8619e-07 |
| SF6 | 6.1123 | 1.1619 | 6.11293 | 6.19597 | 6.1123 | 6.11786 | 2.1455e-07 |
| 14C | 83.4476 | 8.34476 | 83.45815 | 83.28477 | 83.5607 | 83.54421 | 0.01355 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.98522 |
| Relative L1 at L1 optimum (%) | 0.13554 |
| Relative L1 at chi-square optimum (%) | 0.2068 |
| Published chi-square | 0.18302 |
| Chi-square at L1 optimum | 0.0001837 |
| Chi-square at chi-square optimum | 0.00015694 |
| L1 optimum distance from published point | 0.00425 |
| Chi-square optimum distance from published point | 0.00402 |
| Distance between deterministic optima | 0.00023573 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 5000 |
| Retained draws represented here | 24006 |
| Maximum R-hat | 1.02703 |
| Minimum bulk ESS | 198.68411 |
| Minimum tail ESS | 297.67987 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.3323 |
| Maximum absolute parameter correlation | 0.94436 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 24.53293 | [11.48966, 61.58073] | 1.02089 |
| std | 58.41938 | [8.8845, 249.53318] | 2.05966 |
| p10 | 1.78599 | [1.11059, 3.79093] | 0.75038 |
| p25 | 3.45718 | [2.19952, 5.66216] | 0.50079 |
| p50 | 8.24687 | [5.87053, 9.31381] | 0.20876 |
| p75 | 18.59616 | [14.51561, 28.47736] | 0.37539 |
| p90 | 57.21285 | [22.36873, 111.40892] | 0.77815 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
