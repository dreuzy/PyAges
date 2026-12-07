:orphan:

# FLORPAS1-10__L108

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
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
| c1__mean_age | [0.01, 100] | 26.49005 | 25.15194 | 26.93786 | 25.74163 | [24.98865, 26.89856] | 0.0371 |
| fraction_component_1 | [0, 1] | 0.1238 | 0.10856 | 0.12512 | 0.1133 | [0.10863, 0.12413] | 0.06841 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.21003 | 0.021 | 0.20028 | 0.19694 | 0.17256 | 0.19975 | -1.78393 |
| SF6 | 0.27192 | 0.05438 | 0.27215 | 0.27883 | 0.27226 | 0.27153 | 0.00632 |
| 14C | 12.8 | 2.56 | 14.81076 | 14.70499 | 12.8 | 14.91493 | -5.1742e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 23.65526 |
| Relative L1 at L1 optimum (%) | 17.96571 |
| Relative L1 at chi-square optimum (%) | 21.56365 |
| Published chi-square | 0.95812 |
| Chi-square at L1 optimum | 3.18245 |
| Chi-square at chi-square optimum | 0.92242 |
| L1 optimum distance from published point | 0.01434 |
| Chi-square optimum distance from published point | 0.0033 |
| Distance between deterministic optima | 0.01722 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00529 |
| Minimum bulk ESS | 1469.701 |
| Minimum tail ESS | 1667.36039 |
| Mean acceptance rate | 0.65513 |
| Minimum sampled relative L1 (%) | 17.93239 |
| Maximum absolute parameter correlation | 0.87291 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 44338 | [43797, 44572] | 0.00873 |
| std | 17183 | [16923, 17757] | 0.02426 |
| p10 | 30.13143 | [29.6611, 30.62924] | 0.01607 |
| p25 | 42885 | [42615, 42997] | 0.00446 |
| p50 | 48395 | [48274, 48446] | 0.00178 |
| p75 | 53704 | [53626, 53737] | 0.00103 |
| p90 | 58726 | [58667, 58752] | 0.00072737 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
