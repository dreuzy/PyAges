:orphan:

# PDBRPAS1-35__L614

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 9.93282 | 9.60371 | 10.32472 | 9.46794 | [9.16021, 10.0608] | 0.04756 |
| model_parameter_1 | [1e-06, 10] | 0.02435 | 1e-06 | 0.02167 | 0.03002 | [0.01182, 0.06308] | 0.8538 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.11285 | 0.41129 | 4.40638 | 4.38769 | 4.29843 | 4.31727 | 0.45121 |
| 3He(trit) | 3.08 | 0.616 | 3.272 | 3.25811 | 3.08 | 3.37337 | -7.1936e-10 |
| 14C | 112.9099 | 22.58198 | 104.74061 | 104.55654 | 104.33447 | 104.80861 | -0.37975 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 19.86344 |
| Relative L1 at L1 optimum (%) | 12.10706 |
| Relative L1 at chi-square optimum (%) | 21.67033 |
| Published chi-square | 0.66698 |
| Chi-square at L1 optimum | 0.3478 |
| Chi-square at chi-square optimum | 0.60256 |
| L1 optimum distance from published point | 0.0029 |
| Chi-square optimum distance from published point | 0.00278 |
| Distance between deterministic optima | 0.00532 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00617 |
| Minimum bulk ESS | 1047.11115 |
| Minimum tail ESS | 880.68032 |
| Mean acceptance rate | 0.08377 |
| Minimum sampled relative L1 (%) | 15.72013 |
| Maximum absolute parameter correlation | 0.15033 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 9.46794 | [9.16021, 10.0608] | 0.04756 |
| std | 2.33675 | [1.4687, 3.39975] | 0.41319 |
| p10 | 6.81689 | [5.69205, 7.91144] | 0.16279 |
| p25 | 7.89368 | [6.99213, 8.67496] | 0.10659 |
| p50 | 9.19601 | [8.75951, 9.77377] | 0.05515 |
| p75 | 10.92381 | [10.24398, 11.60424] | 0.06226 |
| p90 | 12.7352 | [11.33037, 14.17745] | 0.11178 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
