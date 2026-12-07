:orphan:

# METXPAS1-71__L387

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 12824] | 4274.65041 | 4273.58492 | 4273.58492 | 4581.25204 | [4257.57137, 4927.20933] | 0.07308 |
| fraction_component_1 | [0, 1] | 0.04564 | 0.04536 | 0.04536 | 0.04536 | [0.04404, 0.0467] | 0.02936 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.10031 | 0.01003 | 0.10031 | 0.10093 | 0.10031 | 0.10031 | -6.6405e-14 |
| 14C | 62.04113 | 6.20411 | 62.04113 | 62.03622 | 62.04113 | 62.04113 | -9.9227e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.62204 |
| Relative L1 at L1 optimum (%) | 9.9891e-11 |
| Relative L1 at chi-square optimum (%) | 1.2713e-12 |
| Published chi-square | 0.00377 |
| Chi-square at L1 optimum | 9.8464e-23 |
| Chi-square at chi-square optimum | 1.6161e-26 |
| L1 optimum distance from published point | 0.00020556 |
| Chi-square optimum distance from published point | 0.00020556 |
| Distance between deterministic optima | 5.8233e-13 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00971 |
| Minimum bulk ESS | 1754.2471 |
| Minimum tail ESS | 2228.41333 |
| Mean acceptance rate | 0.00633 |
| Minimum sampled relative L1 (%) | 0.10879 |
| Maximum absolute parameter correlation | 0.00881 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4373.75945 | [4063.73729, 4708.13882] | 0.07367 |
| std | 1145.80157 | [1061.95576, 1230.53465] | 0.07356 |
| p10 | 3632.869 | [3375.47171, 3909.7027] | 0.07353 |
| p25 | 4056.80049 | [3769.67515, 4366.16365] | 0.07352 |
| p50 | 4498.20777 | [4179.57561, 4839.1047] | 0.07331 |
| p75 | 4963.02166 | [4611.93233, 5338.49233] | 0.0732 |
| p90 | 5413.68516 | [5031.1992, 5823.03813] | 0.07313 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
