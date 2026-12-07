:orphan:

# PDBRPAS1-15__L601

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 5.69922 | 6.01919 | 5.63688 | 8.68293 | [4.71962, 26.19578] | 1.23669 |
| model_parameter_1 | [1e-06, 10] | 0.21176 | 0.17325 | 0.19401 | 1.95513 | [0.29427, 8.22879] | 2.02915 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.70219 | 0.47022 | 4.79157 | 4.77154 | 4.70219 | 4.78027 | -9.5639e-11 |
| SF6 | 7.9048 | 1.85419 | 6.76612 | 6.84762 | 6.7564 | 6.86109 | -0.61936 |
| 14C | 110.65008 | 22.13002 | 102.07287 | 101.88282 | 102.07892 | 101.83887 | -0.38731 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 22.77198 |
| Relative L1 at L1 optimum (%) | 22.27406 |
| Relative L1 at chi-square optimum (%) | 22.82711 |
| Published chi-square | 0.50378 |
| Chi-square at L1 optimum | 0.53361 |
| Chi-square at chi-square optimum | 0.50295 |
| L1 optimum distance from published point | 0.00354 |
| Chi-square optimum distance from published point | 0.00133 |
| Distance between deterministic optima | 0.00308 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.04114 |
| Minimum bulk ESS | 164.66252 |
| Minimum tail ESS | 262.35605 |
| Mean acceptance rate | 0.4667 |
| Minimum sampled relative L1 (%) | 22.54028 |
| Maximum absolute parameter correlation | 0.81792 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.68293 | [4.71962, 26.19578] | 1.23669 |
| std | 16.78988 | [3.72153, 100.80884] | 2.89124 |
| p10 | 0.79652 | [0.40723, 1.86078] | 0.91244 |
| p25 | 1.51061 | [0.78813, 2.77639] | 0.6581 |
| p50 | 3.58648 | [1.94419, 4.72179] | 0.38723 |
| p75 | 8.04766 | [4.92458, 13.43921] | 0.52901 |
| p90 | 19.45716 | [9.23204, 49.58685] | 1.03702 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
