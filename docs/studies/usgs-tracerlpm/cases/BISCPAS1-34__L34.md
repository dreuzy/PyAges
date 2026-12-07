:orphan:

# BISCPAS1-34__L34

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
| mean_age | [0.01, 100] | 6.05131 | 6.06562 | 6.06652 | 5.94671 | [5.38391, 6.32183] | 0.07886 |
| model_parameter_1 | [1e-06, 10] | 1.00836 | 1.02081 | 1.02035 | 1.09701 | [0.88665, 1.6638] | 0.35421 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.05329 | 0.20533 | 2.05327 | 2.05219 | 2.05329 | 2.05318 | -6.7443e-10 |
| 3He(trit) | 1.4 | 0.28 | 1.4 | 1.38575 | 1.4 | 1.40003 | -6.9352e-11 |
| 14C | 91.14885 | 18.22977 | 91.11727 | 90.964 | 90.9699 | 90.97048 | -0.00982 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.2746 |
| Relative L1 at L1 optimum (%) | 0.19632 |
| Relative L1 at chi-square optimum (%) | 0.20351 |
| Published chi-square | 0.00272 |
| Chi-square at L1 optimum | 9.6358e-05 |
| Chi-square at chi-square optimum | 9.6048e-05 |
| L1 optimum distance from published point | 0.00088585 |
| Chi-square optimum distance from published point | 0.00085414 |
| Distance between deterministic optima | 3.3336e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.03211 |
| Minimum bulk ESS | 167.37457 |
| Minimum tail ESS | 416.35763 |
| Mean acceptance rate | 0.296 |
| Minimum sampled relative L1 (%) | 0.29544 |
| Maximum absolute parameter correlation | 0.34888 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5.94671 | [5.38391, 6.32183] | 0.07886 |
| std | 8.80874 | [8.37468, 9.7683] | 0.0791 |
| p10 | 0.79512 | [0.51388, 0.99795] | 0.3044 |
| p25 | 1.39855 | [0.94092, 1.7157] | 0.277 |
| p50 | 2.91752 | [2.11642, 3.42243] | 0.22382 |
| p75 | 6.64707 | [5.40763, 7.34865] | 0.14601 |
| p90 | 14.0978 | [12.94891, 14.72105] | 0.06285 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
