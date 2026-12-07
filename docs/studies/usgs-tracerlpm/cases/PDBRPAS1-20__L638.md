:orphan:

# PDBRPAS1-20__L638

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| c1__mean_age | [0.01, 100] | 12.34292 | 11.10744 | 12.59698 | 9.65162 | [7.24054, 12.80073] | 0.28804 |
| fraction_component_1 | [0, 1] | 0.53045 | 0.48543 | 0.53777 | 0.48312 | [0.42937, 0.55126] | 0.12614 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.73981 | 0.17398 | 1.78864 | 1.78506 | 1.73981 | 1.78848 | -1.021e-14 |
| SF6 | 3.83834 | 1.02064 | 2.68902 | 2.72621 | 2.62933 | 2.73323 | -1.18455 |
| 14C | 99.38588 | 19.87718 | 100.86698 | 100.7551 | 99.85127 | 100.92821 | 0.02341 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 32.95237 |
| Relative L1 at L1 optimum (%) | 31.96632 |
| Relative L1 at chi-square optimum (%) | 33.14015 |
| Published chi-square | 1.25968 |
| Chi-square at L1 optimum | 1.40371 |
| Chi-square at chi-square optimum | 1.25662 |
| L1 optimum distance from published point | 0.03301 |
| Chi-square optimum distance from published point | 0.00548 |
| Distance between deterministic optima | 0.03848 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00387 |
| Minimum bulk ESS | 1864.77943 |
| Minimum tail ESS | 1985.90137 |
| Mean acceptance rate | 0.41223 |
| Minimum sampled relative L1 (%) | 31.53526 |
| Maximum absolute parameter correlation | 0.85578 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 263.19139 | [231.39555, 288.5779] | 0.10863 |
| std | 249.45958 | [246.45114, 250.50422] | 0.00812 |
| p10 | 8.54071 | [6.43965, 11.17119] | 0.277 |
| p25 | 9.67043 | [7.32844, 12.50833] | 0.26782 |
| p50 | 382.03039 | [14.46537, 420.63979] | 0.5316 |
| p75 | 497.92491 | [485.12718, 506.05569] | 0.02102 |
| p90 | 559.29288 | [551.26928, 564.71147] | 0.01202 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
