:orphan:

# CMORPAS1-18__L750

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 4He |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 2.1081e+05] | 70271 | 70235 | 70235 | 70160 | [67954, 71970] | 0.02862 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 1.6627e-05 | 3.3255e-06 | 1.6637e-05 | 1.6636e-05 | 1.6627e-05 | 1.6627e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.05217 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 6.8042e-06 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00017381 |
| Chi-square optimum distance from published point | 0.00017381 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00411 |
| Minimum bulk ESS | 989.78956 |
| Minimum tail ESS | 833.62229 |
| Mean acceptance rate | 0.7373 |
| Minimum sampled relative L1 (%) | 0.00098141 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 70160 | [67954, 71970] | 0.02862 |
| std | 9922.16617 | [9610.20325, 10178] | 0.02862 |
| p10 | 57995 | [56172, 59491] | 0.02862 |
| p25 | 63165 | [61179, 64794] | 0.02862 |
| p50 | 69467 | [67283, 71259] | 0.02862 |
| p75 | 76400 | [73997, 78370] | 0.02862 |
| p90 | 83216 | [80600, 85363] | 0.02862 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
