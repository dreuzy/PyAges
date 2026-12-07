:orphan:

# FLORPAS1-06__L113

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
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
| c2__mean_age | [0.01, 46756] | 15585 | 15615 | 15615 | 15636 | [15000, 16459] | 0.04663 |
| fraction_component_1 | [0, 1] | 0.15204 | 0.15292 | 0.15292 | 0.15324 | [0.14879, 0.1576] | 0.02873 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.25705 | 0.02571 | 0.25705 | 0.25557 | 0.25705 | 0.25705 | -1.0798e-14 |
| 14C | 32.8 | 6.56 | 32.8 | 32.77083 | 32.8 | 32.8 | 4.3326e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.66439 |
| Relative L1 at L1 optimum (%) | 1.9463e-13 |
| Relative L1 at chi-square optimum (%) | 1.0798e-13 |
| Published chi-square | 0.00333 |
| Chi-square at L1 optimum | 1.3536e-28 |
| Chi-square at chi-square optimum | 1.1659e-28 |
| L1 optimum distance from published point | 0.00076452 |
| Chi-square optimum distance from published point | 0.00076452 |
| Distance between deterministic optima | 6.3272e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00431 |
| Minimum bulk ESS | 1569.25344 |
| Minimum tail ESS | 2099.32155 |
| Mean acceptance rate | 0.00713 |
| Minimum sampled relative L1 (%) | 0.07784 |
| Maximum absolute parameter correlation | 0.37934 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13241 | [12746, 13916] | 0.04415 |
| std | 5990.77536 | [5700.27083, 6333.675] | 0.05286 |
| p10 | 10.46453 | [10.39325, 10.54352] | 0.00718 |
| p25 | 13065 | [12564, 13734] | 0.04479 |
| p50 | 14990 | [14394, 15773] | 0.046 |
| p75 | 16702 | [16037, 17573] | 0.04596 |
| p90 | 18295 | [17560, 19251] | 0.04621 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
