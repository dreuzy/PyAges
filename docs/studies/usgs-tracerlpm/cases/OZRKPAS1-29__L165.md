:orphan:

# OZRKPAS1-29__L165

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 6.15751 | 6.1575 | 6.21373 | 45.66789 | [10.28092, 72.53119] | 0.68155 |
| fraction_component_1 | [0, 1] | 0.02952 | 0.02974 | 0.0298 | 0.04075 | [0.01352, 0.07822] | 0.79376 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.144 | 0.01442 | 0.144 | 0.14293 | 0.144 | 0.144 | -1.5452e-06 |
| 14C | 73.13933 | 15.10574 | 73.13933 | 73.13014 | 73.13651 | 73.13914 | -0.00018674 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.75823 |
| Relative L1 at L1 optimum (%) | 0.00387 |
| Relative L1 at chi-square optimum (%) | 0.00057598 |
| Published chi-square | 0.00555 |
| Chi-square at L1 optimum | 3.4874e-08 |
| Chi-square at chi-square optimum | 1.1394e-09 |
| L1 optimum distance from published point | 0.00015682 |
| Chi-square optimum distance from published point | 0.00044325 |
| Distance between deterministic optima | 0.00039956 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 10000 |
| Retained draws represented here | 48006 |
| Maximum R-hat | 1.03336 |
| Minimum bulk ESS | 134.34697 |
| Minimum tail ESS | 336.47547 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.01194 |
| Maximum absolute parameter correlation | 0.36027 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2591.24147 | [2494.46621, 2664.15032] | 0.03274 |
| std | 646.63949 | [487.41188, 795.13444] | 0.23794 |
| p10 | 2152.33195 | [2022.77074, 2208.86271] | 0.04323 |
| p25 | 2395.44728 | [2357.67915, 2419.62096] | 0.01293 |
| p50 | 2653.29607 | [2633.42938, 2666.83953] | 0.0063 |
| p75 | 2926.43797 | [2913.14882, 2935.65736] | 0.00385 |
| p90 | 3191.72513 | [3181.38072, 3198.94503] | 0.00275 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
