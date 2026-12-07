:orphan:

# OZRKPAS1-21__L164

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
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
| c1__mean_age | [0.01, 101.03768] | 33.67923 | 34.02807 | 34.02971 | 34.03173 | [33.75966, 34.28698] | 0.00775 |
| fraction_component_1 | [0, 1] | 0.04464 | 0.04495 | 0.04496 | 0.04497 | [0.04399, 0.04595] | 0.02173 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.12539 | 0.01254 | 0.1254 | 0.12178 | 0.12536 | 0.12539 | -0.00268 |
| SF6 | 0.05592 | 0.01118 | 0.05592 | 0.05748 | 0.05592 | 0.05592 | 6.6182e-10 |
| 14C | 77.06712 | 15.41342 | 76.73292 | 76.71086 | 76.75123 | 76.75177 | -0.02049 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.13983 |
| Relative L1 at L1 optimum (%) | 0.43669 |
| Relative L1 at chi-square optimum (%) | 0.41395 |
| Published chi-square | 0.10304 |
| Chi-square at L1 optimum | 0.00042719 |
| Chi-square at chi-square optimum | 0.00041865 |
| L1 optimum distance from published point | 0.00245 |
| Chi-square optimum distance from published point | 0.00246 |
| Distance between deterministic optima | 1.2887e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted ESS extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 12000 |
| Retained draws represented here | 57606 |
| Maximum R-hat | 1.0008 |
| Minimum bulk ESS | 10382 |
| Minimum tail ESS | 11981 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.47231 |
| Maximum absolute parameter correlation | 0.22762 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2293.60002 | [2291.29316, 2295.91101] | 0.00101 |
| std | 591.98268 | [587.84099, 596.06625] | 0.00695 |
| p10 | 1903.84208 | [1901.59585, 1906.05458] | 0.00117 |
| p25 | 2125.76014 | [2124.93417, 2126.58202] | 0.00038759 |
| p50 | 2356.56365 | [2356.11575, 2357.01018] | 0.00018977 |
| p75 | 2599.98055 | [2599.67852, 2600.2818] | 0.00011601 |
| p90 | 2836.07566 | [2835.83992, 2836.31084] | 8.3022e-05 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
