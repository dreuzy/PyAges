:orphan:

# PDBRPAS1-16__L602

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 21.0044 | 23.50323 | 20.96885 | 24.14551 | [21.41862, 28.69593] | 0.1507 |
| model_parameter_1 | [1e-06, 10] | 1.19001 | 0.71165 | 1.13565 | 0.93496 | [0.64811, 1.36833] | 0.38516 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.37618 | 0.43762 | 4.33045 | 4.3007 | 4.12643 | 4.28986 | -0.57068 |
| 3He(trit) | 19.5 | 3.9 | 15.31753 | 15.14654 | 19.5 | 15.35277 | 9.6162e-11 |
| SF6 | 5.17291 | 0.51183 | 4.76137 | 4.81606 | 4.1312 | 4.7808 | -2.03523 |
| 14C | 113.1054 | 22.62108 | 107.72714 | 107.58101 | 109.97609 | 107.72753 | -0.13834 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 35.83278 |
| Relative L1 at L1 optimum (%) | 28.6112 |
| Relative L1 at chi-square optimum (%) | 35.5749 |
| Published chi-square | 1.82152 |
| Chi-square at L1 optimum | 4.48699 |
| Chi-square at chi-square optimum | 1.8131 |
| L1 optimum distance from published point | 0.03816 |
| Chi-square optimum distance from published point | 0.00385 |
| Distance between deterministic optima | 0.03493 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01255 |
| Minimum bulk ESS | 351.75907 |
| Minimum tail ESS | 228.39083 |
| Mean acceptance rate | 0.4286 |
| Minimum sampled relative L1 (%) | 28.6138 |
| Maximum absolute parameter correlation | 0.64839 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 24.14551 | [21.41862, 28.69593] | 0.1507 |
| std | 32.99439 | [24.97624, 46.31544] | 0.32338 |
| p10 | 3.78063 | [2.95244, 4.47154] | 0.20091 |
| p25 | 6.57548 | [5.24988, 7.42404] | 0.16532 |
| p50 | 13.39469 | [11.07435, 14.21032] | 0.11706 |
| p75 | 28.14036 | [25.0595, 31.36573] | 0.11205 |
| p90 | 56.26256 | [48.11351, 68.82857] | 0.18409 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
