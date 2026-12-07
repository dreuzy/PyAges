:orphan:

# CMORPAS1-60__L795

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
| mean_age | [0.01, 1.1685e+05] | 38949 | 38913 | 38913 | 38915 | [38684, 39161] | 0.00613 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.61999 | 0.162 | 1.61999 | 1.6132 | 1.61999 | 1.61999 | 4.112e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.4192 |
| Relative L1 at L1 optimum (%) | 4.112e-14 |
| Relative L1 at chi-square optimum (%) | 5.4826e-14 |
| Published chi-square | 0.00176 |
| Chi-square at L1 optimum | 1.6908e-29 |
| Chi-square at chi-square optimum | 3.0059e-29 |
| L1 optimum distance from published point | 0.00030923 |
| Chi-square optimum distance from published point | 0.00030923 |
| Distance between deterministic optima | 2.4908e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00523 |
| Minimum bulk ESS | 1661.5517 |
| Minimum tail ESS | 1624.8067 |
| Mean acceptance rate | 0.0833 |
| Minimum sampled relative L1 (%) | 0.00075677 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 38915 | [38684, 39161] | 0.00613 |
| std | 5503.46579 | [5470.68098, 5538.16777] | 0.00613 |
| p10 | 32168 | [31976, 32371] | 0.00613 |
| p25 | 35035 | [34827, 35256] | 0.00613 |
| p50 | 38531 | [38301, 38774] | 0.00613 |
| p75 | 42376 | [42124, 42643] | 0.00613 |
| p90 | 46157 | [45882, 46448] | 0.00613 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
