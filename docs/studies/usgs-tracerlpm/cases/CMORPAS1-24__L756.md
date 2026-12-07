:orphan:

# CMORPAS1-24__L756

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
| mean_age | [0.01, 22116] | 7372.13114 | 7371.75791 | 7371.75791 | 7369.35081 | [7150.55948, 7568.90436] | 0.02838 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 1.3947e-06 | 2.7894e-07 | 1.3953e-06 | 1.3948e-06 | 1.3947e-06 | 1.3947e-06 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00506 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 6.4083e-08 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 1.6876e-05 |
| Chi-square optimum distance from published point | 1.6876e-05 |
| Distance between deterministic optima | 4.1123e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00813 |
| Minimum bulk ESS | 1136.20451 |
| Minimum tail ESS | 1276.43768 |
| Mean acceptance rate | 0.73423 |
| Minimum sampled relative L1 (%) | 0.00169 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7369.35081 | [7150.55948, 7568.90436] | 0.02838 |
| std | 1042.18359 | [1011.24182, 1070.40472] | 0.02838 |
| p10 | 6091.57029 | [5910.71545, 6256.523] | 0.02838 |
| p25 | 6634.58899 | [6437.61227, 6814.24603] | 0.02838 |
| p50 | 7296.50454 | [7079.87597, 7494.08549] | 0.02838 |
| p75 | 8024.69562 | [7786.44752, 8241.99515] | 0.02838 |
| p90 | 8740.71038 | [8481.20426, 8977.39876] | 0.02838 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
