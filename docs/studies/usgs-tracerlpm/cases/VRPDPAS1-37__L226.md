:orphan:

# VRPDPAS1-37__L226

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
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
| c1__mean_age | [0.01, 100] | 10.50113 | 10.5012 | 6.34393 | 6.27524 | [1.13195, 8.90211] | 0.61911 |
| fraction_component_1 | [0, 1] | 0.90471 | 0.90355 | 0.76459 | 0.79431 | [0.65714, 0.91592] | 0.16289 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.35737 | 0.04357 | 4.36318 | 4.36279 | 4.35737 | 4.36338 | -1.5604e-07 |
| SF6 | 5.98809 | 0.63581 | 4.75666 | 4.815 | 4.80882 | 4.84913 | -1.85475 |
| 14C | 69.86407 | 3.4932 | 73.4928 | 73.37147 | 73.36507 | 71.16638 | 1.00223 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 24.7351 |
| Relative L1 at L1 optimum (%) | 24.70471 |
| Relative L1 at chi-square optimum (%) | 21.02236 |
| Published chi-square | 4.42777 |
| Chi-square at L1 optimum | 4.44456 |
| Chi-square at chi-square optimum | 3.36694 |
| L1 optimum distance from published point | 0.00081908 |
| Chi-square optimum distance from published point | 0.10335 |
| Distance between deterministic optima | 0.10257 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01458 |
| Minimum bulk ESS | 628.6948 |
| Minimum tail ESS | 434.71921 |
| Mean acceptance rate | 0.2053 |
| Minimum sampled relative L1 (%) | 18.82293 |
| Maximum absolute parameter correlation | 0.86248 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 22.32401 | [14.99218, 29.77152] | 0.33102 |
| std | 31.84282 | [21.3736, 39.87248] | 0.29047 |
| p10 | 5.28749 | [0.96355, 7.42337] | 0.61086 |
| p25 | 5.80371 | [1.06554, 8.12345] | 0.60805 |
| p50 | 6.50085 | [1.2165, 9.03422] | 0.60128 |
| p75 | 9.44534 | [7.39724, 76.31181] | 3.64807 |
| p90 | 83.57745 | [14.04694, 89.85994] | 0.45355 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
