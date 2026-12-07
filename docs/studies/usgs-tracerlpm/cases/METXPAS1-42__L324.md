:orphan:

# METXPAS1-42__L324

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 16.9938 | 17.36005 | 17.11654 | 17.21 | [16.76758, 17.56104] | 0.02305 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.37931 | 0.23793 | 2.33667 | 2.32018 | 2.29379 | 2.31247 | -0.35945 |
| 3He(trit) | 3.84698 | 0.3847 | 3.79596 | 3.77092 | 3.84698 | 3.79963 | -2.432e-09 |
| 14C | 112.75 | 11.275 | 109.59903 | 109.4133 | 109.68994 | 109.50579 | -0.2714 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.42183 |
| Relative L1 at L1 optimum (%) | 6.30856 |
| Relative L1 at chi-square optimum (%) | 6.9172 |
| Published chi-square | 0.18844 |
| Chi-square at L1 optimum | 0.20287 |
| Chi-square at chi-square optimum | 0.17685 |
| L1 optimum distance from published point | 0.00366 |
| Chi-square optimum distance from published point | 0.00123 |
| Distance between deterministic optima | 0.00244 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00581 |
| Minimum bulk ESS | 3634.38149 |
| Minimum tail ESS | 4056.81702 |
| Mean acceptance rate | 0.51623 |
| Minimum sampled relative L1 (%) | 6.30928 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17.21 | [16.76758, 17.56104] | 0.02305 |
| std | 4.70167 | [4.5808, 4.79757] | 0.02305 |
| p10 | 10.94731 | [10.66588, 11.1706] | 0.02305 |
| p25 | 13.09395 | [12.75734, 13.36103] | 0.02305 |
| p50 | 16.94213 | [16.50659, 17.2877] | 0.02305 |
| p75 | 21.18935 | [20.64463, 21.62155] | 0.02305 |
| p90 | 23.96636 | [23.35025, 24.45521] | 0.02305 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
