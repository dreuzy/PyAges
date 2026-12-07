:orphan:

# BISCPAS1-07__L7

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 24.96479 | 25.42714 | 25.40573 | 25.32285 | [24.8573, 25.79013] | 0.01842 |
| model_parameter_1 | [1e-06, 10] | 0.02228 | 0.02703 | 0.02697 | 0.02551 | [0.01543, 0.03226] | 0.32984 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.08777 | 0.10878 | 1.08736 | 1.0685 | 1.08777 | 1.08733 | 1.7212e-07 |
| SF6 | 2.77334 | 0.55467 | 2.77636 | 2.84253 | 2.77334 | 2.77712 | -9.1513e-13 |
| 14C | 62.27994 | 12.45599 | 62.87278 | 62.71059 | 63.04936 | 63.03644 | 0.06177 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.95792 |
| Relative L1 at L1 optimum (%) | 1.23542 |
| Relative L1 at chi-square optimum (%) | 1.39175 |
| Published chi-square | 0.04814 |
| Chi-square at L1 optimum | 0.00382 |
| Chi-square at chi-square optimum | 0.00375 |
| L1 optimum distance from published point | 0.00329 |
| Chi-square optimum distance from published point | 0.00314 |
| Distance between deterministic optima | 0.00015148 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted ESS extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 15000 |
| Retained draws represented here | 72006 |
| Maximum R-hat | 1.0106 |
| Minimum bulk ESS | 559.78616 |
| Minimum tail ESS | 375.62938 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 1.26332 |
| Maximum absolute parameter correlation | 0.99736 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 25.32285 | [24.8573, 25.79013] | 0.01842 |
| std | 5.7386 | [4.40569, 6.46148] | 0.17912 |
| p10 | 18.60046 | [17.74553, 19.83214] | 0.05609 |
| p25 | 21.29406 | [20.61804, 22.12114] | 0.03529 |
| p50 | 24.73512 | [24.28538, 25.14929] | 0.01746 |
| p75 | 28.71662 | [27.71082, 29.45744] | 0.03041 |
| p90 | 32.90946 | [30.89705, 34.14947] | 0.04941 |

## Available objective-surface figures

![BISCPAS1-07__L7: Objective surface by chain](../figures/BISCPAS1-07__L7/objective_surface_by_chain.png)

![BISCPAS1-07__L7: Objective surface full](../figures/BISCPAS1-07__L7/objective_surface_full.png)

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
