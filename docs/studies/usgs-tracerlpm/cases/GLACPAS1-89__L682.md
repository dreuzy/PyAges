:orphan:

# GLACPAS1-89__L682

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.7474 | 64.62723 | 64.62723 | 16.96337 | [11.49982, 31.49519] | 0.58937 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.2884 | 0.52884 | 5.2884 | 5.27083 | 5.2884 | 5.2884 | 2.18e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.33226 |
| Relative L1 at L1 optimum (%) | 2.18e-11 |
| Relative L1 at chi-square optimum (%) | 8.1119e-12 |
| Published chi-square | 0.0011 |
| Chi-square at L1 optimum | 4.7523e-24 |
| Chi-square at chi-square optimum | 6.5803e-25 |
| L1 optimum distance from published point | 0.52885 |
| Chi-square optimum distance from published point | 0.52885 |
| Distance between deterministic optima | 3.2404e-14 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01062 |
| Minimum bulk ESS | 1048.66055 |
| Minimum tail ESS | 581.23494 |
| Mean acceptance rate | 0.5197 |
| Minimum sampled relative L1 (%) | 0.00023394 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.96337 | [11.49982, 31.49519] | 0.58937 |
| std | 2.39898 | [1.62632, 4.45409] | 0.58937 |
| p10 | 14.02207 | [9.50585, 26.0342] | 0.58937 |
| p25 | 15.27203 | [10.35323, 28.35495] | 0.58937 |
| p50 | 16.79568 | [11.38614, 31.18385] | 0.58937 |
| p75 | 18.47189 | [12.52248, 34.296] | 0.58937 |
| p90 | 20.12007 | [13.63981, 37.35611] | 0.58937 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
