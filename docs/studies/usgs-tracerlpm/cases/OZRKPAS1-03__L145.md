:orphan:

# OZRKPAS1-03__L145

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| mean_age | [0.01, 100] | 28.26043 | 28.62893 | 28.60267 | 94.47394 | [84.12348, 98.89582] | 0.07818 |
| model_parameter_1 | [1e-06, 10] | 0.0279 | 0.02887 | 0.02895 | 1.55339 | [1.31525, 1.67921] | 0.11715 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.60815 | 0.26082 | 2.60706 | 2.54984 | 2.60815 | 2.60703 | 7.3724e-07 |
| SF6 | 2.18044 | 0.43609 | 2.18492 | 2.23464 | 2.18044 | 2.18519 | 1.3684e-08 |
| 14C | 115.80876 | 23.16175 | 118.27615 | 117.96445 | 118.44451 | 118.41636 | 0.1138 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.58292 |
| Relative L1 at L1 optimum (%) | 2.27595 |
| Relative L1 at chi-square optimum (%) | 2.51208 |
| Published chi-square | 0.07409 |
| Chi-square at L1 optimum | 0.01295 |
| Chi-square at chi-square optimum | 0.01281 |
| L1 optimum distance from published point | 0.00261 |
| Chi-square optimum distance from published point | 0.00242 |
| Distance between deterministic optima | 0.00018577 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00952 |
| Minimum bulk ESS | 1030.97186 |
| Minimum tail ESS | 639.76294 |
| Mean acceptance rate | 0.5931 |
| Minimum sampled relative L1 (%) | 13.14776 |
| Maximum absolute parameter correlation | 0.96159 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 94.47394 | [84.12348, 98.89582] | 0.07818 |
| std | 166.45773 | [136.81886, 180.86745] | 0.13231 |
| p10 | 9.46181 | [9.12871, 9.92452] | 0.04205 |
| p25 | 17.21773 | [16.70029, 17.85885] | 0.03364 |
| p50 | 38.22508 | [36.99933, 39.21826] | 0.02902 |
| p75 | 96.5707 | [90.06318, 99.64463] | 0.04961 |
| p90 | 228.99545 | [202.67252, 239.97806] | 0.08145 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
