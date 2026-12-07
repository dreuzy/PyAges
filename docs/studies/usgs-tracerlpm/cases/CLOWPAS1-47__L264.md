:orphan:

# CLOWPAS1-47__L264

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6 |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 106.16313] | 35.38771 | 35.66267 | 35.66267 | 35.66428 | [35.40382, 35.92826] | 0.00735 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 0.81066 | 0.59996 | 0.81066 | 0.83469 | 0.81066 | 0.81066 | 5.5514e-16 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.96458 |
| Relative L1 at L1 optimum (%) | 4.1086e-14 |
| Relative L1 at chi-square optimum (%) | 4.1086e-14 |
| Published chi-square | 0.0016 |
| Chi-square at L1 optimum | 3.0819e-31 |
| Chi-square at chi-square optimum | 3.0819e-31 |
| L1 optimum distance from published point | 0.00259 |
| Chi-square optimum distance from published point | 0.00259 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00457 |
| Minimum bulk ESS | 954.71695 |
| Minimum tail ESS | 1041.0784 |
| Mean acceptance rate | 0.73737 |
| Minimum sampled relative L1 (%) | 0.00052501 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 35.66428 | [35.40382, 35.92826] | 0.00735 |
| std | 7.13286 | [7.08076, 7.18565] | 0.00735 |
| p10 | 29.28295 | [29.06909, 29.49969] | 0.00735 |
| p25 | 30.58342 | [30.36006, 30.80979] | 0.00735 |
| p50 | 33.47554 | [33.23107, 33.72332] | 0.00735 |
| p75 | 38.41966 | [38.13908, 38.70403] | 0.00735 |
| p90 | 44.95543 | [44.62712, 45.28818] | 0.00735 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
