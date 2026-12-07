:orphan:

# HPAQPAS1-62__L1184

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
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
| c2__mean_age | [0.01, 361.82821] | 120.6094 | 166.74558 | 121.17323 | 222.92741 | [134.35912, 324.824] | 0.42719 |
| fraction_component_1 | [0, 1] | 0.07451 | 0.07844 | 0.07552 | 0.07871 | [0.07576, 0.08117] | 0.03437 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.2163 | 0.01082 | 0.21643 | 0.21393 | 0.2163 | 0.21645 | 3.0563e-08 |
| SF6 | 2.44989 | 3.1721 | 0.26223 | 0.2668 | 0.28089 | 0.27044 | -0.68378 |
| 14C | 114.2883 | 11.42883 | 79.20338 | 79.18643 | 79.04738 | 79.19563 | -3.08351 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 120.91819 |
| Relative L1 at L1 optimum (%) | 119.36988 |
| Relative L1 at chi-square optimum (%) | 119.73603 |
| Published chi-square | 9.95477 |
| Chi-square at L1 optimum | 9.97559 |
| Chi-square at chi-square optimum | 9.90047 |
| L1 optimum distance from published point | 0.09021 |
| Chi-square optimum distance from published point | 0.00131 |
| Distance between deterministic optima | 0.08909 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00345 |
| Minimum bulk ESS | 1646.45266 |
| Minimum tail ESS | 1687.4215 |
| Mean acceptance rate | 0.27207 |
| Minimum sampled relative L1 (%) | 119.39947 |
| Maximum absolute parameter correlation | 0.35208 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 206.7687 | [125.63325, 300.51582] | 0.42289 |
| std | 62.50177 | [35.71151, 93.17051] | 0.45966 |
| p10 | 166.52503 | [101.06373, 242.45809] | 0.42454 |
| p25 | 194.40636 | [117.36604, 283.44449] | 0.42714 |
| p50 | 217.33667 | [131.01125, 316.74016] | 0.42728 |
| p75 | 240.49206 | [144.93114, 350.41726] | 0.42722 |
| p90 | 262.66867 | [158.28436, 382.69809] | 0.42718 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
