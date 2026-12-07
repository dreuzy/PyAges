:orphan:

# METXPAS1-55__L372

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 184.87157] | 61.62386 | 61.92755 | 61.92755 | 20.03706 | [15.09925, 62.58792] | 1.18502 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 110.57344 | 11.05734 | 110.57344 | 111.182 | 110.57344 | 110.57344 | -1.3623e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.55037 |
| Relative L1 at L1 optimum (%) | 1.3623e-12 |
| Relative L1 at chi-square optimum (%) | 1.0282e-13 |
| Published chi-square | 0.00303 |
| Chi-square at L1 optimum | 1.8559e-26 |
| Chi-square at chi-square optimum | 1.0571e-28 |
| L1 optimum distance from published point | 0.00164 |
| Chi-square optimum distance from published point | 0.00164 |
| Distance between deterministic optima | 1.3876e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00402 |
| Minimum bulk ESS | 2026.29585 |
| Minimum tail ESS | 4182.47751 |
| Mean acceptance rate | 0.35133 |
| Minimum sampled relative L1 (%) | 0.00184 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20.03706 | [15.09925, 62.58792] | 1.18502 |
| std | 2.83367 | [2.13536, 8.85127] | 1.18502 |
| p10 | 16.56281 | [12.48117, 51.73572] | 1.18502 |
| p25 | 18.03927 | [13.59378, 56.34758] | 1.18502 |
| p50 | 19.839 | [14.94999, 61.96923] | 1.18502 |
| p75 | 21.81893 | [16.442, 68.15376] | 1.18502 |
| p90 | 23.76575 | [17.90906, 74.23488] | 1.18502 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
