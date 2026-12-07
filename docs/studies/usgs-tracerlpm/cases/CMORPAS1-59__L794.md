:orphan:

# CMORPAS1-59__L794

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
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
| mean_age | [0.01, 56643] | 18881 | 18881 | 18881 | 18885 | [18595, 19187] | 0.01567 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 14.74465 | 1.47446 | 14.74463 | 14.74475 | 14.74465 | 14.74465 | 2.53e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00071489 |
| Relative L1 at L1 optimum (%) | 2.53e-13 |
| Relative L1 at chi-square optimum (%) | 8.4332e-14 |
| Published chi-square | 5.1106e-09 |
| Chi-square at L1 optimum | 6.4007e-28 |
| Chi-square at chi-square optimum | 7.1119e-29 |
| L1 optimum distance from published point | 1.3152e-06 |
| Chi-square optimum distance from published point | 1.3152e-06 |
| Distance between deterministic optima | 1.1561e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00639 |
| Minimum bulk ESS | 802.35025 |
| Minimum tail ESS | 1034.2008 |
| Mean acceptance rate | 0.73187 |
| Minimum sampled relative L1 (%) | 0.00033247 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18885 | [18595, 19187] | 0.01567 |
| std | 2670.80209 | [2629.76938, 2713.45587] | 0.01567 |
| p10 | 15611 | [15371, 15860] | 0.01567 |
| p25 | 17002 | [16741, 17274] | 0.01567 |
| p50 | 18699 | [18411, 18997] | 0.01567 |
| p75 | 20565 | [20249, 20893] | 0.01567 |
| p90 | 22400 | [22056, 22758] | 0.01567 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
