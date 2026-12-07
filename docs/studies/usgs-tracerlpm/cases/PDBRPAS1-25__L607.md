:orphan:

# PDBRPAS1-25__L607

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 9.58476 | 12.09044 | 9.70543 | 11.78717 | [9.53541, 12.7342] | 0.13569 |
| model_parameter_1 | [1e-06, 10] | 0.25412 | 0.0748 | 0.24982 | 0.09562 | [0.0314, 0.25008] | 1.14349 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.53605 | 0.55361 | 4.92412 | 4.90152 | 4.16526 | 4.87923 | -2.47612 |
| 3He(trit) | 4.09 | 0.818 | 4.25196 | 4.20096 | 4.09 | 4.25932 | 6.3223e-10 |
| SF6 | 4.88474 | 0.69359 | 5.82397 | 5.89973 | 5.2199 | 5.86987 | 0.48322 |
| 14C | 113.12234 | 22.62447 | 104.75969 | 104.55907 | 106.01457 | 104.64111 | -0.31416 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 42.52343 |
| Relative L1 at L1 optimum (%) | 37.90568 |
| Relative L1 at chi-square optimum (%) | 43.66896 |
| Published chi-square | 3.61687 |
| Chi-square at L1 optimum | 6.46335 |
| Chi-square at chi-square optimum | 3.60834 |
| L1 optimum distance from published point | 0.02179 |
| Chi-square optimum distance from published point | 0.00090566 |
| Distance between deterministic optima | 0.02092 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02021 |
| Minimum bulk ESS | 349.94973 |
| Minimum tail ESS | 362.34855 |
| Mean acceptance rate | 0.06243 |
| Minimum sampled relative L1 (%) | 37.91348 |
| Maximum absolute parameter correlation | 0.96162 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 11.78717 | [9.53541, 12.7342] | 0.13569 |
| std | 5.17915 | [3.18414, 6.74173] | 0.34345 |
| p10 | 6.32642 | [3.42125, 8.96438] | 0.43809 |
| p25 | 8.11889 | [4.95776, 10.39672] | 0.33496 |
| p50 | 10.79597 | [7.67837, 12.33657] | 0.21574 |
| p75 | 14.17945 | [12.04134, 14.78333] | 0.09669 |
| p90 | 18.15029 | [16.58872, 18.79294] | 0.06072 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
