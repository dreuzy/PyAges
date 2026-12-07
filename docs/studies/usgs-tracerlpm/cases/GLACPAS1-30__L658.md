:orphan:

# GLACPAS1-30__L658

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 18.44646 | 18.07339 | 18.53558 | 18.10943 | [17.81732, 18.45633] | 0.01764 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.8558 | 0.48558 | 5.3558 | 5.29457 | 5.31466 | 5.2902 | 0.94497 |
| 3He(trit) | 9.67247 | 1.93449 | 10.0998 | 9.97908 | 9.67247 | 10.0546 | -3.673e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 12.2059 |
| Relative L1 at L1 optimum (%) | 9.44966 |
| Relative L1 at chi-square optimum (%) | 12.89659 |
| Published chi-square | 0.84162 |
| Chi-square at L1 optimum | 0.89296 |
| Chi-square at chi-square optimum | 0.83932 |
| L1 optimum distance from published point | 0.00373 |
| Chi-square optimum distance from published point | 0.00089133 |
| Distance between deterministic optima | 0.00462 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00698 |
| Minimum bulk ESS | 3435.6956 |
| Minimum tail ESS | 3746.38101 |
| Mean acceptance rate | 0.49913 |
| Minimum sampled relative L1 (%) | 9.45034 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18.10943 | [17.81732, 18.45633] | 0.01764 |
| std | 4.74525 | [4.66871, 4.83615] | 0.01764 |
| p10 | 12.90491 | [12.69675, 13.15211] | 0.01764 |
| p25 | 14.17703 | [13.94835, 14.4486] | 0.01764 |
| p50 | 16.90341 | [16.63075, 17.2272] | 0.01764 |
| p75 | 21.12241 | [20.78171, 21.52703] | 0.01764 |
| p90 | 25.50282 | [25.09146, 25.99134] | 0.01764 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
