:orphan:

# BISCPAS1-01__L2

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
| mean_age | [0.01, 100] | 25.59162 | 25.62531 | 25.58508 | 25.28104 | [24.39326, 25.85524] | 0.02891 |
| model_parameter_1 | [1e-06, 10] | 0.00299 | 0.00385 | 0.00388 | 0.00501 | [0.00298, 0.01246] | 0.94706 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.98433 | 0.09843 | 0.98501 | 0.97271 | 0.98425 | 0.98494 | -0.00075965 |
| 3He(trit) | 3.205 | 0.641 | 3.19608 | 3.1492 | 3.205 | 3.19698 | -2.1951e-09 |
| 14C | 77.76784 | 15.55357 | 79.95891 | 79.76816 | 79.81193 | 79.78785 | 0.13142 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.49306 |
| Relative L1 at L1 optimum (%) | 2.63605 |
| Relative L1 at chi-square optimum (%) | 2.9107 |
| Published chi-square | 0.03804 |
| Chi-square at L1 optimum | 0.01727 |
| Chi-square at chi-square optimum | 0.01706 |
| L1 optimum distance from published point | 0.00024584 |
| Chi-square optimum distance from published point | 7.7758e-05 |
| Distance between deterministic optima | 0.00028446 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted ESS extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 6000 |
| Retained draws represented here | 28806 |
| Maximum R-hat | 1.00419 |
| Minimum bulk ESS | 2550.25762 |
| Minimum tail ESS | 3823.40455 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 2.7919 |
| Maximum absolute parameter correlation | 0.82252 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 25.28104 | [24.39326, 25.85524] | 0.02891 |
| std | 2.53409 | [1.9728, 3.87761] | 0.37584 |
| p10 | 22.16794 | [19.78561, 23.21924] | 0.07745 |
| p25 | 23.53342 | [21.75524, 24.36897] | 0.05553 |
| p50 | 25.14662 | [24.11697, 25.76179] | 0.0327 |
| p75 | 26.98437 | [26.45033, 27.37049] | 0.01705 |
| p90 | 28.7608 | [28.04527, 29.75757] | 0.02977 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
