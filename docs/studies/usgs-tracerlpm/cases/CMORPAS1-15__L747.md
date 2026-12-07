:orphan:

# CMORPAS1-15__L747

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
| mean_age | [0.01, 2.3147e+05] | 77156 | 77149 | 77149 | 77097 | [74947, 79209] | 0.02764 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 2.579e-05 | 5.1581e-06 | 2.5794e-05 | 2.5793e-05 | 2.579e-05 | 2.579e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00898 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 2.0156e-07 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 2.9928e-05 |
| Chi-square optimum distance from published point | 2.9928e-05 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00121 |
| Minimum bulk ESS | 1337.42973 |
| Minimum tail ESS | 1396.4443 |
| Mean acceptance rate | 0.74607 |
| Minimum sampled relative L1 (%) | 0.00012138 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 77097 | [74947, 79209] | 0.02764 |
| std | 10903 | [10599, 11202] | 0.02764 |
| p10 | 63729 | [61952, 65475] | 0.02764 |
| p25 | 69410 | [67475, 71312] | 0.02764 |
| p50 | 76335 | [74207, 78426] | 0.02764 |
| p75 | 83953 | [81612, 86253] | 0.02764 |
| p90 | 91444 | [88894, 93949] | 0.02764 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
