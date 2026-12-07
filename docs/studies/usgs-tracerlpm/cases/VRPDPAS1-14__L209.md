:orphan:

# VRPDPAS1-14__L209

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 9.97781 | 9.95364 | 9.9656 | 10.50643 | [9.92808, 11.57888] | 0.07856 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.82759 | 0.03828 | 3.8257 | 3.82265 | 3.82759 | 3.82515 | -4.3857e-12 |
| SF6 | 5.00882 | 0.52421 | 5.35574 | 5.42379 | 5.42921 | 5.42653 | 0.80196 |
| 14C | 89.43542 | 4.47177 | 89.65566 | 89.4851 | 89.47177 | 89.47836 | 0.00813 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 8.46927 |
| Relative L1 at L1 optimum (%) | 8.43373 |
| Relative L1 at chi-square optimum (%) | 8.45128 |
| Published chi-square | 0.64338 |
| Chi-square at L1 optimum | 0.6432 |
| Chi-square at chi-square optimum | 0.6391 |
| L1 optimum distance from published point | 0.00024175 |
| Chi-square optimum distance from published point | 0.00012212 |
| Distance between deterministic optima | 0.00011963 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00142 |
| Minimum bulk ESS | 2612.65115 |
| Minimum tail ESS | 3671.64254 |
| Mean acceptance rate | 0.66307 |
| Minimum sampled relative L1 (%) | 8.43457 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.50643 | [9.92808, 11.57888] | 0.07856 |
| std | 1.48583 | [1.40404, 1.6375] | 0.07856 |
| p10 | 8.68471 | [8.20664, 9.57121] | 0.07856 |
| p25 | 9.45889 | [8.9382, 10.42441] | 0.07856 |
| p50 | 10.40257 | [9.82994, 11.46442] | 0.07856 |
| p75 | 11.44075 | [10.81097, 12.60857] | 0.07856 |
| p90 | 12.46157 | [11.77559, 13.73359] | 0.07856 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
