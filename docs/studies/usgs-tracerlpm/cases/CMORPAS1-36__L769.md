:orphan:

# CMORPAS1-36__L769

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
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
| c2__mean_age | [0.01, 962.11154] | 320.70385 | 320.70385 | 321.43265 | 310.62143 | [173.31879, 502.1408] | 0.5293 |
| fraction_component_1 | [0, 1] | 0.0216 | 0.02251 | 0.02251 | 0.02246 | [0.02157, 0.0231] | 0.03408 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.12853 | 0.01285 | 0.12388 | 0.12337 | 0.12853 | 0.12853 | -2.9249e-07 |
| 14C | 97.35908 | 9.73591 | 97.35875 | 97.35685 | 97.36854 | 97.35908 | 0.0009723 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.01579 |
| Relative L1 at L1 optimum (%) | 0.00973 |
| Relative L1 at chi-square optimum (%) | 2.1666e-05 |
| Published chi-square | 0.16108 |
| Chi-square at L1 optimum | 9.4536e-07 |
| Chi-square at chi-square optimum | 4.585e-12 |
| L1 optimum distance from published point | 0.00063878 |
| Chi-square optimum distance from published point | 0.00083364 |
| Distance between deterministic optima | 0.00053565 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0093 |
| Minimum bulk ESS | 825.70351 |
| Minimum tail ESS | 301.18132 |
| Mean acceptance rate | 0.04667 |
| Minimum sampled relative L1 (%) | 0.05605 |
| Maximum absolute parameter correlation | 0.27933 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 304.07658 | [169.88299, 491.20424] | 0.52836 |
| std | 61.49623 | [33.33193, 100.49705] | 0.54609 |
| p10 | 252.21634 | [140.75084, 407.62252] | 0.52905 |
| p25 | 277.52354 | [154.80756, 448.51427] | 0.52916 |
| p50 | 306.33416 | [170.89822, 495.13039] | 0.52921 |
| p75 | 337.40702 | [188.24651, 545.39122] | 0.52925 |
| p90 | 367.76509 | [205.19056, 594.4813] | 0.52927 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
