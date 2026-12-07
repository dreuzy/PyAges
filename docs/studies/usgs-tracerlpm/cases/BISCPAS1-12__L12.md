:orphan:

# BISCPAS1-12__L12

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 9.98938 | 9.23272 | 10.02503 | 10.02238 | [9.2579, 10.90723] | 0.08228 |
| model_parameter_1 | [1e-06, 10] | 0.16098 | 0.21802 | 0.16361 | 0.14902 | [0.06545, 0.2164] | 0.50649 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.66771 | 0.16677 | 1.60148 | 1.59614 | 1.66771 | 1.59561 | -5.1087e-06 |
| 3He(trit) | 1.22 | 0.244 | 1.24393 | 1.23389 | 1.22 | 1.24582 | -2.005e-09 |
| SF6 | 5.23629 | 1.04726 | 6.15548 | 6.2364 | 6.44915 | 6.22895 | 1.15813 |
| 14C | 91.49189 | 18.29838 | 93.32514 | 93.14189 | 92.73655 | 93.16696 | 0.06802 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 26.33327 |
| Relative L1 at L1 optimum (%) | 24.52307 |
| Relative L1 at chi-square optimum (%) | 27.22812 |
| Published chi-square | 1.10754 |
| Chi-square at L1 optimum | 1.34589 |
| Chi-square at chi-square optimum | 1.10496 |
| L1 optimum distance from published point | 0.0067 |
| Chi-square optimum distance from published point | 0.00031347 |
| Distance between deterministic optima | 0.0068 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00782 |
| Minimum bulk ESS | 1427.88221 |
| Minimum tail ESS | 1667.0437 |
| Mean acceptance rate | 0.08343 |
| Minimum sampled relative L1 (%) | 24.60381 |
| Maximum absolute parameter correlation | 0.92972 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.02238 | [9.2579, 10.90723] | 0.08228 |
| std | 5.48578 | [3.91401, 6.12109] | 0.20116 |
| p10 | 4.55424 | [3.55721, 6.51405] | 0.32463 |
| p25 | 6.16579 | [5.06684, 8.07552] | 0.24398 |
| p50 | 8.752 | [7.6603, 10.25503] | 0.14824 |
| p75 | 12.39009 | [11.64796, 13.03491] | 0.05597 |
| p90 | 16.96218 | [15.99324, 17.37297] | 0.04067 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
