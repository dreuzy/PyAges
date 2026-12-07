:orphan:

# VRPDPAS1-17__L210

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.04841 | 10.04657 | 10.04014 | 10.04256 | [9.74452, 10.40996] | 0.03313 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.80878 | 0.03809 | 3.81055 | 3.8084 | 3.80878 | 3.8101 | -7.8119e-13 |
| 3He(trit) | 2.80037 | 0.11897 | 2.87437 | 2.87377 | 2.87337 | 2.872 | 0.61366 |
| SF6 | 4.2523 | 0.54194 | 5.33998 | 5.40428 | 5.40469 | 5.40613 | 2.1264 |
| 14C | 61.40687 | 3.07034 | 61.20345 | 61.09331 | 61.09261 | 61.09019 | -0.10235 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 30.23229 |
| Relative L1 at L1 optimum (%) | 30.21916 |
| Relative L1 at chi-square optimum (%) | 30.24271 |
| Published chi-square | 4.9095 |
| Chi-square at L1 optimum | 4.90862 |
| Chi-square at chi-square optimum | 4.90728 |
| L1 optimum distance from published point | 1.8388e-05 |
| Chi-square optimum distance from published point | 8.2629e-05 |
| Distance between deterministic optima | 6.4241e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00342 |
| Minimum bulk ESS | 3519.88488 |
| Minimum tail ESS | 3928.82482 |
| Mean acceptance rate | 0.5377 |
| Minimum sampled relative L1 (%) | 30.21948 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.04256 | [9.74452, 10.40996] | 0.03313 |
| std | 1.42023 | [1.37808, 1.47219] | 0.03313 |
| p10 | 8.30127 | [8.05491, 8.60497] | 0.03313 |
| p25 | 9.04127 | [8.77294, 9.37204] | 0.03313 |
| p50 | 9.94329 | [9.64819, 10.30706] | 0.03313 |
| p75 | 10.93563 | [10.61108, 11.3357] | 0.03313 |
| p90 | 11.91138 | [11.55787, 12.34715] | 0.03313 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
