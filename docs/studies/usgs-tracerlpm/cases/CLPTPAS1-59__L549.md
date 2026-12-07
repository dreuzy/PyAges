:orphan:

# CLPTPAS1-59__L549

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLPTPAS1 |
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
| c2__mean_age | [0.01, 4105.29219] | 1368.43073 | 1367.86114 | 1367.86114 | 1373.02885 | [1124.10162, 1659.83861] | 0.19509 |
| fraction_component_1 | [0, 1] | 0.07282 | 0.07304 | 0.07304 | 0.07302 | [0.07093, 0.07515] | 0.02889 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.28213 | 0.00282 | 0.28213 | 0.28129 | 0.28213 | 0.28213 | 0 |
| 14C | 59.60195 | 2.9801 | 59.60195 | 59.59455 | 59.60195 | 59.60195 | 9.5372e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.31112 |
| Relative L1 at L1 optimum (%) | 4.7686e-14 |
| Relative L1 at chi-square optimum (%) | 9.8948e-13 |
| Published chi-square | 0.08923 |
| Chi-square at L1 optimum | 9.0958e-29 |
| Chi-square at chi-square optimum | 3.9163e-26 |
| L1 optimum distance from published point | 0.00018283 |
| Chi-square optimum distance from published point | 0.00018283 |
| Distance between deterministic optima | 1.7584e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00313 |
| Minimum bulk ESS | 1845.31077 |
| Minimum tail ESS | 2031.00937 |
| Mean acceptance rate | 0.03387 |
| Minimum sampled relative L1 (%) | 0.08939 |
| Maximum absolute parameter correlation | 0.03578 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1274.44352 | [1042.91213, 1538.23666] | 0.19433 |
| std | 399.44563 | [327.21545, 484.7464] | 0.19719 |
| p10 | 1041.79526 | [852.17368, 1257.6444] | 0.1946 |
| p25 | 1202.05424 | [983.36452, 1452.24472] | 0.19503 |
| p50 | 1340.7458 | [1096.92444, 1620.3319] | 0.19519 |
| p75 | 1482.45572 | [1213.19925, 1791.90078] | 0.19518 |
| p90 | 1618.62285 | [1324.79334, 1956.63704] | 0.19518 |

## Available objective-surface figures

![CLPTPAS1-59__L549: Objective surface by chain](../figures/CLPTPAS1-59__L549/objective_surface_by_chain.png)

![CLPTPAS1-59__L549: Objective surface full](../figures/CLPTPAS1-59__L549/objective_surface_full.png)

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
