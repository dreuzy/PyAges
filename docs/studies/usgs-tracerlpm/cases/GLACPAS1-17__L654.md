:orphan:

# GLACPAS1-17__L654

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 21.86424 | 21.46242 | 21.46245 | 21.41837 | [20.34365, 22.38116] | 0.04756 |
| model_parameter_1 | [1e-06, 10] | 0.02237 | 0.02892 | 0.02892 | 0.02894 | [0.01765, 0.04114] | 0.4059 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.84013 | 0.68401 | 6.84013 | 6.74207 | 6.84013 | 6.84012 | 7.4654e-06 |
| 3He(trit) | 17.51218 | 3.50244 | 17.51218 | 17.21597 | 17.51218 | 17.51218 | -1.5547e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.12496 |
| Relative L1 at L1 optimum (%) | 7.4685e-05 |
| Relative L1 at chi-square optimum (%) | 6.4881e-06 |
| Published chi-square | 0.0277 |
| Chi-square at L1 optimum | 5.5733e-11 |
| Chi-square at chi-square optimum | 3.967e-13 |
| L1 optimum distance from published point | 0.00288 |
| Chi-square optimum distance from published point | 0.00288 |
| Distance between deterministic optima | 2.3611e-07 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00766 |
| Minimum bulk ESS | 1315.67054 |
| Minimum tail ESS | 1434.92863 |
| Mean acceptance rate | 0.05263 |
| Minimum sampled relative L1 (%) | 0.04151 |
| Maximum absolute parameter correlation | 0.94085 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21.41837 | [20.34365, 22.38116] | 0.04756 |
| std | 5.1535 | [4.20306, 5.84784] | 0.15958 |
| p10 | 15.33195 | [13.64142, 17.31069] | 0.11966 |
| p25 | 17.71032 | [16.16549, 19.38074] | 0.09077 |
| p50 | 20.81215 | [19.56179, 21.98836] | 0.0583 |
| p75 | 24.43833 | [23.58315, 25.02994] | 0.0296 |
| p90 | 28.16784 | [27.59284, 28.52464] | 0.01654 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
