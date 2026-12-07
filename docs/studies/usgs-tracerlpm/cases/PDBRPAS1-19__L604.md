:orphan:

# PDBRPAS1-19__L604

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 28.05985 | 28.73685 | 28.73685 | 40.75546 | [28.66201, 63.07739] | 0.42222 |
| model_parameter_1 | [1e-06, 10] | 0.10338 | 0.11047 | 0.11047 | 0.32635 | [0.20463, 3.63584] | 5.25694 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.1442 | 0.41442 | 4.1442 | 4.05111 | 4.1442 | 4.1442 | -1.6673e-08 |
| 14C | 119.44167 | 23.88833 | 119.44167 | 119.17862 | 119.44167 | 119.44167 | 6.445e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.46643 |
| Relative L1 at L1 optimum (%) | 2.9563e-07 |
| Relative L1 at chi-square optimum (%) | 7.2946e-07 |
| Published chi-square | 0.05058 |
| Chi-square at L1 optimum | 3.1954e-16 |
| Chi-square at chi-square optimum | 1.1434e-15 |
| L1 optimum distance from published point | 0.00481 |
| Chi-square optimum distance from published point | 0.00481 |
| Distance between deterministic optima | 2.4184e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.05376 |
| Minimum bulk ESS | 101.5473 |
| Minimum tail ESS | 107.23421 |
| Mean acceptance rate | 0.32557 |
| Minimum sampled relative L1 (%) | 0.2064 |
| Maximum absolute parameter correlation | 0.51194 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 40.75546 | [28.66201, 63.07739] | 0.42222 |
| std | 36.53336 | [19.93457, 116.59115] | 1.32285 |
| p10 | 11.88005 | [2.10236, 19.15155] | 0.71756 |
| p25 | 17.58751 | [4.03898, 27.99721] | 0.68111 |
| p50 | 27.44156 | [10.13357, 44.40345] | 0.62442 |
| p75 | 45.33065 | [30.60993, 71.76828] | 0.45398 |
| p90 | 83.29238 | [52.79658, 118.6007] | 0.39502 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
