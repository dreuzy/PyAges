:orphan:

# METXPAS1-13__L326

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 25.22944 | 25.76115 | 26.32638 | 26.38989 | [25.90853, 26.75604] | 0.01606 |
| c2__mean_age | [0.01, 260.57596] | 86.85865 | 84.03096 | 108.79417 | 165.33771 | [103.79255, 233.26126] | 0.39153 |
| fraction_component_1 | [0, 1] | 0.44498 | 0.45517 | 0.47803 | 0.47988 | [0.46657, 0.49051] | 0.02495 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.94357 | 0.09436 | 0.91466 | 0.90347 | 0.94357 | 0.94357 | 3.3098e-12 |
| SF6 | 1.01447 | 0.10145 | 1.012 | 1.03467 | 1.01338 | 1.01447 | -0.01078 |
| 14C | 107.01771 | 10.70177 | 105.81429 | 105.69883 | 106.12474 | 107.01771 | -0.08344 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.47451 |
| Relative L1 at L1 optimum (%) | 0.94222 |
| Relative L1 at chi-square optimum (%) | 5.2442e-10 |
| Published chi-square | 0.23553 |
| Chi-square at L1 optimum | 0.00708 |
| Chi-square at chi-square optimum | 1.8289e-21 |
| L1 optimum distance from published point | 0.00912 |
| Chi-square optimum distance from published point | 0.0526 |
| Distance between deterministic optima | 0.05653 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00812 |
| Minimum bulk ESS | 860.07696 |
| Minimum tail ESS | 1018.57997 |
| Mean acceptance rate | 0.2161 |
| Minimum sampled relative L1 (%) | 0.19541 |
| Maximum absolute parameter correlation | 0.79854 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 98.57501 | [66.98608, 133.80907] | 0.33894 |
| std | 71.48938 | [40.2447, 105.93167] | 0.45942 |
| p10 | 23.30016 | [22.91473, 23.61174] | 0.01496 |
| p25 | 26.32067 | [25.92204, 26.65772] | 0.01398 |
| p50 | 124.82096 | [75.99154, 177.09778] | 0.40501 |
| p75 | 164.76791 | [103.77821, 232.40591] | 0.39033 |
| p90 | 184.93377 | [116.37191, 261.07388] | 0.39123 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
