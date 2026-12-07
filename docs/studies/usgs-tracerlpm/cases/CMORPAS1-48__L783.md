:orphan:

# CMORPAS1-48__L783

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
| mean_age | [0.01, 42990] | 14330 | 14329 | 14329 | 14323 | [13903, 14692] | 0.02754 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 2.711e-06 | 5.4219e-07 | 2.7117e-06 | 2.7112e-06 | 2.711e-06 | 2.711e-06 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.01004 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 2.5204e-07 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 3.3465e-05 |
| Chi-square optimum distance from published point | 3.3465e-05 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00125 |
| Minimum bulk ESS | 1032.95221 |
| Minimum tail ESS | 1160.12594 |
| Mean acceptance rate | 0.73707 |
| Minimum sampled relative L1 (%) | 7.9868e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14323 | [13903, 14692] | 0.02754 |
| std | 2025.55813 | [1966.13025, 2077.71163] | 0.02754 |
| p10 | 11839 | [11492, 12144] | 0.02754 |
| p25 | 12895 | [12516, 13227] | 0.02754 |
| p50 | 14181 | [13765, 14546] | 0.02754 |
| p75 | 15597 | [15139, 15998] | 0.02754 |
| p90 | 16988 | [16490, 17426] | 0.02754 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
