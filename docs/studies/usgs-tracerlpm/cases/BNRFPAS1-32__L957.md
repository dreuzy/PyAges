:orphan:

# BNRFPAS1-32__L957

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 36286] | 12095 | 11778 | 12095 | 12079 | [11761, 12478] | 0.02967 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 21.27471 | 1.06374 | 20.66074 | 20.65927 | 21.27471 | 20.66036 | -5.0766e-13 |
| 4He | 2.5082e-07 | 1.2541e-08 | 2.4274e-07 | 2.4269e-07 | 2.3633e-07 | 2.4268e-07 | -1.15579 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.13543 |
| Relative L1 at L1 optimum (%) | 5.77894 |
| Relative L1 at chi-square optimum (%) | 6.13486 |
| Published chi-square | 0.75532 |
| Chi-square at L1 optimum | 1.33585 |
| Chi-square at chi-square optimum | 0.75531 |
| L1 optimum distance from published point | 0.00874 |
| Chi-square optimum distance from published point | 1.5697e-05 |
| Distance between deterministic optima | 0.00872 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00244 |
| Minimum bulk ESS | 1393.85014 |
| Minimum tail ESS | 1868.81101 |
| Mean acceptance rate | 0.8304 |
| Minimum sampled relative L1 (%) | 5.77897 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 12079 | [11761, 12478] | 0.02967 |
| std | 1708.23784 | [1663.25786, 1764.63885] | 0.02967 |
| p10 | 9984.66204 | [9721.75372, 10314] | 0.02967 |
| p25 | 10875 | [10588, 11234] | 0.02967 |
| p50 | 11960 | [11645, 12355] | 0.02967 |
| p75 | 13153 | [12807, 13588] | 0.02967 |
| p90 | 14327 | [13950, 14800] | 0.02967 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
