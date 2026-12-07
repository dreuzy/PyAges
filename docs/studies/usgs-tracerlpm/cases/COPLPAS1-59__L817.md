:orphan:

# COPLPAS1-59__L817

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | COPLPAS1 |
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
| c2__mean_age | [0.01, 93854] | 31285 | 31258 | 31258 | 31311 | [30598, 32069] | 0.02349 |
| fraction_component_1 | [0, 1] | 0.05501 | 0.05501 | 0.05501 | 0.05506 | [0.05347, 0.05667] | 0.02908 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.54545 | 0.00545 | 0.54545 | 0.54549 | 0.54545 | 0.54545 | 3.623e-12 |
| 14C | 9.07714 | 0.90771 | 9.07714 | 9.06632 | 9.07714 | 9.07714 | -8.865e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.12567 |
| Relative L1 at L1 optimum (%) | 1.2488e-11 |
| Relative L1 at chi-square optimum (%) | 2.1527e-13 |
| Published chi-square | 0.00018441 |
| Chi-square at L1 optimum | 1.3912e-23 |
| Chi-square at chi-square optimum | 4.6339e-28 |
| L1 optimum distance from published point | 0.00019651 |
| Chi-square optimum distance from published point | 0.00019651 |
| Distance between deterministic optima | 1.8035e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00822 |
| Minimum bulk ESS | 1803.26385 |
| Minimum tail ESS | 1690.99321 |
| Mean acceptance rate | 0.00107 |
| Minimum sampled relative L1 (%) | 0.09725 |
| Maximum absolute parameter correlation | 0.49044 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 29583 | [28943, 30275] | 0.02252 |
| std | 8340.13566 | [8095.9827, 8592.13905] | 0.02975 |
| p10 | 24507 | [23983, 25074] | 0.02224 |
| p25 | 27620 | [27007, 28274] | 0.02294 |
| p50 | 30685 | [29991, 31416] | 0.02322 |
| p75 | 33880 | [33112, 34689] | 0.02327 |
| p90 | 36969 | [36130, 37855] | 0.02333 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
