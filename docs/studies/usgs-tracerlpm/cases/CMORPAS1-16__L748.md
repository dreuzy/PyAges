:orphan:

# CMORPAS1-16__L748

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
| mean_age | [0.01, 7.103e+05] | 2.3677e+05 | 2.3633e+05 | 2.3633e+05 | 2.3631e+05 | [2.2947e+05, 2.431e+05] | 0.02884 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 6.9808e-05 | 1.3962e-05 | 6.9939e-05 | 6.9938e-05 | 6.9808e-05 | 6.9808e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.18633 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 8.68e-05 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00061995 |
| Chi-square optimum distance from published point | 0.00061995 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00413 |
| Minimum bulk ESS | 1026.94019 |
| Minimum tail ESS | 1051.64933 |
| Mean acceptance rate | 0.73813 |
| Minimum sampled relative L1 (%) | 0.00045302 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2.3631e+05 | [2.2947e+05, 2.431e+05] | 0.02884 |
| std | 33420 | [32452, 34379] | 0.02884 |
| p10 | 1.9534e+05 | [1.8968e+05, 2.0094e+05] | 0.02884 |
| p25 | 2.1275e+05 | [2.0659e+05, 2.1886e+05] | 0.02884 |
| p50 | 2.3398e+05 | [2.272e+05, 2.4069e+05] | 0.02884 |
| p75 | 2.5733e+05 | [2.4987e+05, 2.6471e+05] | 0.02884 |
| p90 | 2.8029e+05 | [2.7217e+05, 2.8833e+05] | 0.02884 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
