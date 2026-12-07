:orphan:

# CLOWPAS1-59__L321

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 232.67275] | 77.55758 | 77.33402 | 77.35109 | 76.13733 | [58.1157, 78.32108] | 0.13269 |
| model_parameter_1 | [1e-06, 10] | 1.24916 | 1.28856 | 1.2903 | 1.29885 | [1.16282, 6.41819] | 2.02308 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.84639 | 0.14232 | 2.84639 | 2.81049 | 2.84639 | 2.84639 | 5.5239e-10 |
| 14C | 114 | 5.08738 | 114 | 114.26934 | 114.03259 | 114 | 0.00641 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.49785 |
| Relative L1 at L1 optimum (%) | 0.02858 |
| Relative L1 at chi-square optimum (%) | 1.3334e-07 |
| Published chi-square | 0.06647 |
| Chi-square at L1 optimum | 4.1027e-05 |
| Chi-square at chi-square optimum | 4.4599e-16 |
| L1 optimum distance from published point | 0.00287 |
| Chi-square optimum distance from published point | 0.00298 |
| Distance between deterministic optima | 0.00013388 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted ESS extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 14000 |
| Retained draws represented here | 67206 |
| Maximum R-hat | 1.02254 |
| Minimum bulk ESS | 222.24263 |
| Minimum tail ESS | 162.94253 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.02189 |
| Maximum absolute parameter correlation | 0.61679 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 76.13733 | [58.1157, 78.32108] | 0.13269 |
| std | 32.92716 | [7.75243, 34.63023] | 0.40814 |
| p10 | 47.14115 | [41.9846, 51.96379] | 0.10584 |
| p25 | 53.10914 | [48.04253, 54.91289] | 0.06468 |
| p50 | 65.92837 | [55.73328, 68.13858] | 0.09408 |
| p75 | 88.89302 | [61.05388, 91.34476] | 0.17038 |
| p90 | 119.07292 | [68.33106, 122.69306] | 0.22827 |

## Available objective-surface figures

![CLOWPAS1-59__L321: Objective surface by chain](../figures/CLOWPAS1-59__L321/objective_surface_by_chain.png)

![CLOWPAS1-59__L321: Objective surface full](../figures/CLOWPAS1-59__L321/objective_surface_full.png)

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
