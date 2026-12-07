:orphan:

# PDBRPAS1-30__L636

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
| c1__mean_age | [0.01, 100] | 29.82565 | 30.30562 | 30.30122 | 30.32941 | [30.01304, 30.6262] | 0.01011 |
| fraction_component_1 | [0, 1] | 0.56068 | 0.56666 | 0.56695 | 0.56782 | [0.55688, 0.57782] | 0.01843 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.32602 | 0.1326 | 1.32728 | 1.28945 | 1.32602 | 1.32648 | 1.7279e-11 |
| SF6 | 0.85294 | 0.35064 | 0.85506 | 0.88303 | 0.85294 | 0.85374 | -1.0123e-08 |
| 14C | 90.57703 | 18.11541 | 89.68278 | 89.44263 | 90.23848 | 90.25583 | -0.01869 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.53758 |
| Relative L1 at L1 optimum (%) | 0.37377 |
| Relative L1 at chi-square optimum (%) | 0.4819 |
| Published chi-square | 0.08733 |
| Chi-square at L1 optimum | 0.00034926 |
| Chi-square at chi-square optimum | 0.00033136 |
| L1 optimum distance from published point | 0.00542 |
| Chi-square optimum distance from published point | 0.00556 |
| Distance between deterministic optima | 0.00020653 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00899 |
| Minimum bulk ESS | 1414.812 |
| Minimum tail ESS | 1962.72346 |
| Mean acceptance rate | 0.2865 |
| Minimum sampled relative L1 (%) | 0.41811 |
| Maximum absolute parameter correlation | 0.17868 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2826.30651 | [2761.75769, 2897.21439] | 0.02396 |
| std | 3261.41102 | [3250.73604, 3271.59447] | 0.0032 |
| p10 | 26.33982 | [26.07828, 26.58418] | 0.0096 |
| p25 | 29.40024 | [29.11982, 29.66903] | 0.00934 |
| p50 | 35.46843 | [35.00744, 35.9694] | 0.01356 |
| p75 | 6258.51505 | [6227.57594, 6290.70744] | 0.00504 |
| p90 | 7137.94234 | [7119.99426, 7156.95653] | 0.00259 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
