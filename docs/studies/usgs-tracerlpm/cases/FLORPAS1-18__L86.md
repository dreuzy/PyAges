:orphan:

# FLORPAS1-18__L86

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 28.1804 | 29.06529 | 28.54012 | 28.97057 | [28.49, 29.20893] | 0.01241 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.99687 | 0.09969 | 1.06278 | 1.04172 | 1.062 | 1.04956 | 0.65339 |
| 3He(trit) | 4.69 | 0.938 | 4.38335 | 4.29164 | 4.69 | 4.44785 | -2.9827e-13 |
| 14C | 58.7 | 11.74 | 59.27466 | 59.12313 | 59.64656 | 59.3319 | 0.08063 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 13.71401 |
| Relative L1 at L1 optimum (%) | 8.14648 |
| Relative L1 at chi-square optimum (%) | 11.5256 |
| Published chi-square | 0.3841 |
| Chi-square at L1 optimum | 0.43343 |
| Chi-square at chi-square optimum | 0.34896 |
| L1 optimum distance from published point | 0.00885 |
| Chi-square optimum distance from published point | 0.0036 |
| Distance between deterministic optima | 0.00525 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00503 |
| Minimum bulk ESS | 2648.00543 |
| Minimum tail ESS | 3091.00089 |
| Mean acceptance rate | 0.7314 |
| Minimum sampled relative L1 (%) | 8.14669 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 28.97057 | [28.49, 29.20893] | 0.01241 |
| std | 4.09706 | [4.02909, 4.13077] | 0.01241 |
| p10 | 23.94733 | [23.55008, 24.14436] | 0.01241 |
| p25 | 26.08206 | [25.6494, 26.29665] | 0.01241 |
| p50 | 28.6842 | [28.20837, 28.9202] | 0.01241 |
| p75 | 31.54688 | [31.02357, 31.80643] | 0.01241 |
| p90 | 34.36169 | [33.79169, 34.6444] | 0.01241 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
