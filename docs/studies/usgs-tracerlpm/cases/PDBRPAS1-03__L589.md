:orphan:

# PDBRPAS1-03__L589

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
| mean_age | [0.01, 100] | 12.06085 | 12.31647 | 12.23042 | 13.24908 | [11.96989, 14.97732] | 0.1135 |
| model_parameter_1 | [1e-06, 10] | 0.00297 | 1e-06 | 1e-06 | 0.01856 | [0.00349, 0.06767] | 1.72917 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.47649 | 0.24765 | 2.61143 | 2.61996 | 2.47649 | 2.50529 | 5.293e-09 |
| SF6 | 7.04671 | 1.57109 | 5.1151 | 5.18741 | 5.13031 | 5.14969 | -1.21979 |
| 14C | 120.03399 | 24.0068 | 106.16644 | 105.95163 | 106.11615 | 106.06003 | -0.57975 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 43.91075 |
| Relative L1 at L1 optimum (%) | 38.79061 |
| Relative L1 at chi-square optimum (%) | 39.72531 |
| Published chi-square | 2.08027 |
| Chi-square at L1 optimum | 1.82399 |
| Chi-square at chi-square optimum | 1.81028 |
| L1 optimum distance from published point | 0.00182 |
| Chi-square optimum distance from published point | 0.00122 |
| Distance between deterministic optima | 0.00060852 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02596 |
| Minimum bulk ESS | 179.84161 |
| Minimum tail ESS | 155.78973 |
| Mean acceptance rate | 0.2795 |
| Minimum sampled relative L1 (%) | 39.30424 |
| Maximum absolute parameter correlation | 0.84887 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13.24908 | [11.96989, 14.97732] | 0.1135 |
| std | 2.52061 | [1.06613, 5.10383] | 0.80094 |
| p10 | 10.29539 | [7.78792, 11.78128] | 0.19394 |
| p25 | 11.56987 | [9.49923, 12.65277] | 0.13628 |
| p50 | 12.97165 | [11.54847, 14.34803] | 0.10791 |
| p75 | 14.65457 | [13.08856, 17.42085] | 0.14781 |
| p90 | 16.55689 | [13.8171, 21.26138] | 0.22481 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
