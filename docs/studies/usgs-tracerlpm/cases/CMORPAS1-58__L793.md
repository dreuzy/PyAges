:orphan:

# CMORPAS1-58__L793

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
| mean_age | [0.01, 1.2532e+05] | 41774 | 41642 | 41642 | 41646 | [41450, 41878] | 0.00514 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.17285 | 0.11729 | 1.17285 | 1.15431 | 1.17285 | 1.17285 | 2.766e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.58153 |
| Relative L1 at L1 optimum (%) | 2.766e-11 |
| Relative L1 at chi-square optimum (%) | 4.733e-13 |
| Published chi-square | 0.02501 |
| Chi-square at L1 optimum | 7.6506e-24 |
| Chi-square at chi-square optimum | 2.2401e-27 |
| L1 optimum distance from published point | 0.00105 |
| Chi-square optimum distance from published point | 0.00105 |
| Distance between deterministic optima | 1.7766e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00312 |
| Minimum bulk ESS | 1598.92938 |
| Minimum tail ESS | 1854.12476 |
| Mean acceptance rate | 0.09873 |
| Minimum sampled relative L1 (%) | 0.00707 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 41646 | [41450, 41878] | 0.00514 |
| std | 5889.61578 | [5861.84521, 5922.40439] | 0.00514 |
| p10 | 34425 | [34263, 34616] | 0.00514 |
| p25 | 37494 | [37317, 37702] | 0.00514 |
| p50 | 41234 | [41040, 41464] | 0.00514 |
| p75 | 45349 | [45136, 45602] | 0.00514 |
| p90 | 49396 | [49163, 49671] | 0.00514 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
