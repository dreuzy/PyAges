:orphan:

# FLORPAS1-22__L87

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6 |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.15696 | 8.08645 | 8.20214 | 8.18441 | [7.94651, 8.58552] | 0.03904 |
| model_parameter_1 | [1e-06, 10] | 0.01577 | 0.01534 | 0.01665 | 0.02518 | [0.01001, 0.0677] | 1.14561 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.86207 | 0.18621 | 1.8556 | 1.85632 | 1.86207 | 1.85444 | -3.1813e-08 |
| 3He(trit) | 1.06 | 0.212 | 1.07526 | 1.07333 | 1.06497 | 1.07926 | 0.02346 |
| SF6 | 5.91303 | 1.18261 | 6.20757 | 6.28594 | 6.30474 | 6.2745 | 0.33123 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.87302 |
| Relative L1 at L1 optimum (%) | 7.09368 |
| Relative L1 at chi-square optimum (%) | 8.33973 |
| Published chi-square | 0.10434 |
| Chi-square at L1 optimum | 0.11026 |
| Chi-square at chi-square optimum | 0.10335 |
| L1 optimum distance from published point | 0.00049957 |
| Chi-square optimum distance from published point | 0.0003255 |
| Distance between deterministic optima | 0.00082342 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01309 |
| Minimum bulk ESS | 887.12054 |
| Minimum tail ESS | 1161.25794 |
| Mean acceptance rate | 0.1866 |
| Minimum sampled relative L1 (%) | 6.84489 |
| Maximum absolute parameter correlation | 0.07634 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.18441 | [7.94651, 8.58552] | 0.03904 |
| std | 1.84506 | [1.14171, 3.06683] | 0.5217 |
| p10 | 6.02882 | [4.90649, 6.74683] | 0.15263 |
| p25 | 6.89286 | [6.07601, 7.39844] | 0.09593 |
| p50 | 7.97729 | [7.61567, 8.30269] | 0.04306 |
| p75 | 9.29487 | [8.78801, 10.02872] | 0.06674 |
| p90 | 10.65892 | [9.59746, 12.42513] | 0.13264 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
