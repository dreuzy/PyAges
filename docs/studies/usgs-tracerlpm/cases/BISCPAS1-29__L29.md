:orphan:

# BISCPAS1-29__L29

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 6.73457 | 6.10268 | 7.34018 | 6.16985 | [5.95094, 6.46786] | 0.04189 |
| model_parameter_1 | [1e-06, 10] | 0.00756 | 0.09866 | 0.085 | 0.12376 | [0.059, 0.21788] | 0.6419 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.57367 | 0.15737 | 1.8655 | 1.87417 | 1.85768 | 1.75402 | 1.8048 |
| 3He(trit) | 0.74 | 0.148 | 0.85246 | 0.85817 | 0.74 | 0.86938 | -2.236e-09 |
| 14C | 92.85036 | 18.57007 | 91.36719 | 91.20465 | 90.86283 | 91.56008 | -0.10703 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 36.83656 |
| Relative L1 at L1 optimum (%) | 20.18854 |
| Relative L1 at chi-square optimum (%) | 30.3345 |
| Published chi-square | 4.29174 |
| Chi-square at L1 optimum | 3.26875 |
| Chi-square at chi-square optimum | 2.08253 |
| L1 optimum distance from published point | 0.00784 |
| Chi-square optimum distance from published point | 0.00695 |
| Distance between deterministic optima | 0.0088 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00534 |
| Minimum bulk ESS | 1277.178 |
| Minimum tail ESS | 1325.92485 |
| Mean acceptance rate | 0.31667 |
| Minimum sampled relative L1 (%) | 19.10324 |
| Maximum absolute parameter correlation | 0.15341 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6.16985 | [5.95094, 6.46786] | 0.04189 |
| std | 3.09443 | [2.10706, 4.08894] | 0.32023 |
| p10 | 3.05088 | [2.36523, 3.80691] | 0.23627 |
| p25 | 4.02992 | [3.35523, 4.66256] | 0.1622 |
| p50 | 5.54096 | [5.0612, 5.89885] | 0.07559 |
| p75 | 7.62911 | [7.16299, 7.9997] | 0.05484 |
| p90 | 10.29773 | [8.87696, 11.41266] | 0.12312 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
