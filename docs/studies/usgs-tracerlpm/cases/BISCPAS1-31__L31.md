:orphan:

# BISCPAS1-31__L31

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
| mean_age | [0.01, 100] | 8.52566 | 8.53517 | 8.52961 | 8.42251 | [7.79078, 8.81975] | 0.06108 |
| model_parameter_1 | [1e-06, 10] | 0.47614 | 0.48518 | 0.48601 | 0.50383 | [0.43826, 0.64569] | 0.20585 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.81505 | 0.1815 | 1.8157 | 1.81224 | 1.81505 | 1.81559 | -6.7591e-06 |
| 3He(trit) | 1.68 | 0.336 | 1.67963 | 1.65615 | 1.68 | 1.6797 | -4.4005e-09 |
| 14C | 101.5037 | 20.30074 | 102.79517 | 102.57861 | 102.58583 | 102.58215 | 0.0533 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.63347 |
| Relative L1 at L1 optimum (%) | 1.06616 |
| Relative L1 at chi-square optimum (%) | 1.11024 |
| Published chi-square | 0.00808 |
| Chi-square at L1 optimum | 0.00284 |
| Chi-square at chi-square optimum | 0.00283 |
| L1 optimum distance from published point | 0.00064252 |
| Chi-square optimum distance from published point | 0.00069792 |
| Distance between deterministic optima | 7.0365e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01031 |
| Minimum bulk ESS | 773.88833 |
| Minimum tail ESS | 733.36328 |
| Mean acceptance rate | 0.14903 |
| Minimum sampled relative L1 (%) | 1.19259 |
| Maximum absolute parameter correlation | 0.6305 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.42251 | [7.79078, 8.81975] | 0.06108 |
| std | 8.48282 | [8.20516, 8.87859] | 0.03969 |
| p10 | 1.99334 | [1.55494, 2.27753] | 0.18125 |
| p25 | 3.18903 | [2.56964, 3.57883] | 0.15823 |
| p50 | 5.68236 | [4.82037, 6.19926] | 0.12133 |
| p75 | 10.47389 | [9.48617, 11.04757] | 0.07454 |
| p90 | 18.06885 | [17.37001, 18.55408] | 0.03277 |

## Available objective-surface figures

![BISCPAS1-31__L31: Objective surface by chain](../figures/BISCPAS1-31__L31/objective_surface_by_chain.png)

![BISCPAS1-31__L31: Objective surface full](../figures/BISCPAS1-31__L31/objective_surface_full.png)

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
