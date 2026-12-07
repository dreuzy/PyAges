:orphan:

# FLORPAS1-32__L109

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
| c1__mean_age | [0.01, 100] | 13.04341 | 13.90331 | 13.31779 | 13.83736 | [12.20737, 15.36825] | 0.11422 |
| fraction_component_1 | [0, 1] | 0.10097 | 0.09931 | 0.10235 | 0.11064 | [0.09912, 0.12672] | 0.12472 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.14107 | 0.01411 | 0.14862 | 0.14809 | 0.14107 | 0.14844 | 1.7884e-09 |
| SF6 | 0.71256 | 0.14251 | 0.50917 | 0.51627 | 0.48864 | 0.51705 | -1.57124 |
| 14C | 32.3 | 6.46 | 29.68979 | 29.66635 | 29.58158 | 29.80268 | -0.42081 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 40.68187 |
| Relative L1 at L1 optimum (%) | 39.84101 |
| Relative L1 at chi-square optimum (%) | 40.39534 |
| Published chi-square | 2.31144 |
| Chi-square at L1 optimum | 2.64588 |
| Chi-square at chi-square optimum | 2.30461 |
| L1 optimum distance from published point | 0.00619 |
| Chi-square optimum distance from published point | 0.00217 |
| Distance between deterministic optima | 0.00467 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00378 |
| Minimum bulk ESS | 1761.52718 |
| Minimum tail ESS | 2090.2552 |
| Mean acceptance rate | 0.62113 |
| Minimum sampled relative L1 (%) | 39.8536 |
| Maximum absolute parameter correlation | 0.34939 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13342 | [13101, 13514] | 0.01549 |
| std | 5109.04349 | [4910.27799, 5364.34427] | 0.04444 |
| p10 | 17.06415 | [14.80253, 9630.33434] | 281.74665 |
| p25 | 12885 | [12764, 12965] | 0.00779 |
| p50 | 14527 | [14474, 14565] | 0.00314 |
| p75 | 16117 | [16082, 16141] | 0.00183 |
| p90 | 17622 | [17596, 17641] | 0.00129 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
