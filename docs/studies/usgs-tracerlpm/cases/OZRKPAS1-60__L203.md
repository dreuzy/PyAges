:orphan:

# OZRKPAS1-60__L203

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| c2__mean_age | [0.01, 37269] | 12423 | 12393 | 12393 | 12387 | [12006, 12803] | 0.03218 |
| fraction_component_1 | [0, 1] | 0.06401 | 0.06328 | 0.06328 | 0.06333 | [0.06152, 0.06509] | 0.0282 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.26646 | 0.02665 | 0.26646 | 0.26956 | 0.26646 | 0.26646 | 1.7708e-13 |
| 14C | 31.5606 | 0.59094 | 31.5606 | 31.54706 | 31.5606 | 31.5606 | -1.2926e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.20578 |
| Relative L1 at L1 optimum (%) | 2.5973e-11 |
| Relative L1 at chi-square optimum (%) | 1.0504e-05 |
| Published chi-square | 0.01405 |
| Chi-square at L1 optimum | 1.6711e-22 |
| Chi-square at chi-square optimum | 1.0878e-12 |
| L1 optimum distance from published point | 0.00076693 |
| Chi-square optimum distance from published point | 0.00076693 |
| Distance between deterministic optima | 4.9455e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00828 |
| Minimum bulk ESS | 1729.19021 |
| Minimum tail ESS | 1634.82603 |
| Mean acceptance rate | 0.0174 |
| Minimum sampled relative L1 (%) | 0.12163 |
| Maximum absolute parameter correlation | 0.13569 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 11607 | [11247, 11987] | 0.03187 |
| std | 3460.95824 | [3335.8016, 3588.82606] | 0.03655 |
| p10 | 9579.12677 | [9280.42452, 9889.44086] | 0.03179 |
| p25 | 10890 | [10556, 11252] | 0.03196 |
| p50 | 12119 | [11747, 12523] | 0.03204 |
| p75 | 13391 | [12977, 13837] | 0.03213 |
| p90 | 14615 | [14165, 15105] | 0.03214 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
