:orphan:

# CMORPAS1-37__L770

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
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
| mean_age | [0.01, 100] | 21.91786 | 24.44088 | 20.71004 | 94.23764 | [83.811, 98.8314] | 0.07969 |
| model_parameter_1 | [1e-06, 10] | 0.02852 | 0.03647 | 1e-06 | 2.39405 | [2.04004, 2.60239] | 0.11745 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.30094 | 0.53009 | 4.97138 | 4.94679 | 5.30094 | 5.28009 | -2.6822e-08 |
| SF6 | 2.54675 | 0.54959 | 2.97235 | 2.99193 | 2.54675 | 3.19008 | -7.7324e-09 |
| 14C | 89.54 | 8.954 | 113.50225 | 113.42003 | 116.18785 | 110.78323 | 2.97608 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 50.83103 |
| Relative L1 at L1 optimum (%) | 29.76083 |
| Relative L1 at chi-square optimum (%) | 49.37918 |
| Published chi-square | 8.21521 |
| Chi-square at L1 optimum | 8.85707 |
| Chi-square at chi-square optimum | 7.00048 |
| L1 optimum distance from published point | 0.01785 |
| Chi-square optimum distance from published point | 0.00878 |
| Distance between deterministic optima | 0.02651 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 11000 |
| Retained draws represented here | 52806 |
| Maximum R-hat | 1.00436 |
| Minimum bulk ESS | 1536.59206 |
| Minimum tail ESS | 489.6258 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 31.14653 |
| Maximum absolute parameter correlation | 0.96526 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 94.23764 | [83.811, 98.8314] | 0.07969 |
| std | 206.61568 | [169.95043, 224.22066] | 0.13133 |
| p10 | 6.46996 | [6.17877, 6.82042] | 0.04959 |
| p25 | 12.18111 | [11.68272, 12.74701] | 0.04369 |
| p50 | 28.98786 | [27.82425, 29.96717] | 0.03696 |
| p75 | 82.45855 | [77.71572, 85.09774] | 0.04476 |
| p90 | 225.9525 | [202.72616, 235.72688] | 0.07303 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
