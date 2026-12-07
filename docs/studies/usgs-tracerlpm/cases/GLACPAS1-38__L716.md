:orphan:

# GLACPAS1-38__L716

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| c2__mean_age | [0.01, 1.359e+05] | 45299 | 44761 | 44761 | 44781 | [44182, 45466] | 0.01433 |
| fraction_component_1 | [0, 1] | 0.00964 | 0.00947 | 0.00947 | 0.00948 | [0.00919, 0.00976] | 0.03015 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.21317 | 0.02132 | 0.21317 | 0.21691 | 0.21317 | 0.21317 | -2.1744e-13 |
| 14C | 1.9 | 0.19 | 1.9 | 1.8654 | 1.9 | 1.9 | -1.5193e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.57746 |
| Relative L1 at L1 optimum (%) | 2.3264e-12 |
| Relative L1 at chi-square optimum (%) | 1.0186e-11 |
| Published chi-square | 0.06401 |
| Chi-square at L1 optimum | 4.7513e-26 |
| Chi-square at chi-square optimum | 6.8168e-25 |
| L1 optimum distance from published point | 0.0028 |
| Chi-square optimum distance from published point | 0.0028 |
| Distance between deterministic optima | 8.1774e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00498 |
| Minimum bulk ESS | 1701.9102 |
| Minimum tail ESS | 1880.34589 |
| Mean acceptance rate | 0.0007 |
| Minimum sampled relative L1 (%) | 0.10624 |
| Maximum absolute parameter correlation | 0.51729 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 44356 | [43773, 45025] | 0.01411 |
| std | 7648.70029 | [7519.14334, 7792.58518] | 0.01788 |
| p10 | 36753 | [36268, 37312] | 0.0142 |
| p25 | 40187 | [39652, 40800] | 0.01429 |
| p50 | 44263 | [43672, 44939] | 0.01431 |
| p75 | 48712 | [48061, 49457] | 0.01433 |
| p90 | 53074 | [52365, 53886] | 0.01433 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
