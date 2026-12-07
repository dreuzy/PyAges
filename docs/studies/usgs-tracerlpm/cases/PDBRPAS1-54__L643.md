:orphan:

# PDBRPAS1-54__L643

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | BMM-DM-DM |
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
| c1__mean_age | [0.01, 100] | 12.03933 | 6.78808 | 7.51437 | 6.01276 | [2.18742, 9.16662] | 0.58037 |
| fraction_component_1 | [0, 1] | 0.42184 | 0.31824 | 0.35051 | 0.29753 | [0.258, 0.3563] | 0.1652 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.77743 | 0.17774 | 1.86799 | 1.86557 | 1.77743 | 1.87319 | -3.4379e-10 |
| SF6 | 6.87859 | 1.33083 | 2.1671 | 2.19358 | 2.06827 | 2.20603 | -3.61454 |
| 14C | 78.58707 | 15.71741 | 85.29273 | 85.21204 | 80.42886 | 81.63686 | 0.11718 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 81.4989 |
| Relative L1 at L1 optimum (%) | 72.2754 |
| Relative L1 at chi-square optimum (%) | 77.19723 |
| Published chi-square | 12.81666 |
| Chi-square at L1 optimum | 13.07862 |
| Chi-square at chi-square optimum | 12.65519 |
| L1 optimum distance from published point | 0.08213 |
| Chi-square optimum distance from published point | 0.05973 |
| Distance between deterministic optima | 0.02339 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00611 |
| Minimum bulk ESS | 872.4156 |
| Minimum tail ESS | 685.74257 |
| Mean acceptance rate | 0.2654 |
| Minimum sampled relative L1 (%) | 70.79258 |
| Maximum absolute parameter correlation | 0.95007 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2109.20916 | [1934.51139, 2226.83896] | 0.0693 |
| std | 1414.10111 | [1361.09907, 1472.25967] | 0.0393 |
| p10 | 5.61166 | [2.06926, 8.36448] | 0.56091 |
| p25 | 7.11286 | [3.07776, 10.79429] | 0.54243 |
| p50 | 2745.35663 | [2668.06248, 2787.46695] | 0.02175 |
| p75 | 3129.2635 | [3091.56296, 3152.02817] | 0.00966 |
| p90 | 3453.84514 | [3426.70103, 3470.5676] | 0.00635 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
