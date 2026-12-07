:orphan:

# CMORPAS1-06__L738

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
| mean_age | [0.01, 72715] | 24238 | 24239 | 24239 | 24243 | [23993, 24499] | 0.01044 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 8.58374 | 0.85837 | 8.58374 | 8.58474 | 8.58374 | 8.58374 | -8.2778e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.01169 |
| Relative L1 at L1 optimum (%) | 8.2778e-14 |
| Relative L1 at chi-square optimum (%) | 4.1389e-14 |
| Published chi-square | 1.3664e-06 |
| Chi-square at L1 optimum | 6.8522e-29 |
| Chi-square at chi-square optimum | 1.713e-29 |
| L1 optimum distance from published point | 1.5225e-05 |
| Chi-square optimum distance from published point | 1.5225e-05 |
| Distance between deterministic optima | 2.0012e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00454 |
| Minimum bulk ESS | 1162.29946 |
| Minimum tail ESS | 1482.55408 |
| Mean acceptance rate | 0.73637 |
| Minimum sampled relative L1 (%) | 0.00112 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 24243 | [23993, 24499] | 0.01044 |
| std | 3428.44358 | [3393.11508, 3464.71831] | 0.01044 |
| p10 | 20039 | [19833, 20251] | 0.01044 |
| p25 | 21826 | [21601, 22057] | 0.01044 |
| p50 | 24003 | [23756, 24257] | 0.01044 |
| p75 | 26399 | [26127, 26678] | 0.01044 |
| p90 | 28754 | [28458, 29058] | 0.01044 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
