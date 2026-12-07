:orphan:

# CMORPAS1-11__L743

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
| mean_age | [0.01, 22548] | 7515.97335 | 7516.32863 | 7516.32863 | 7521.32618 | [7288.37147, 7765.2208] | 0.0317 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 43.97075 | 4.39708 | 43.97075 | 43.97257 | 43.97075 | 43.97075 | 1.4543e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00414 |
| Relative L1 at L1 optimum (%) | 1.4543e-13 |
| Relative L1 at chi-square optimum (%) | 3.5551e-13 |
| Published chi-square | 1.7099e-07 |
| Chi-square at L1 optimum | 2.1151e-28 |
| Chi-square at chi-square optimum | 1.2639e-27 |
| L1 optimum distance from published point | 1.5757e-05 |
| Chi-square optimum distance from published point | 1.5757e-05 |
| Distance between deterministic optima | 2.4e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00721 |
| Minimum bulk ESS | 1078.65927 |
| Minimum tail ESS | 1138.36177 |
| Mean acceptance rate | 0.73457 |
| Minimum sampled relative L1 (%) | 8.678e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7521.32618 | [7288.37147, 7765.2208] | 0.0317 |
| std | 1063.67615 | [1030.73138, 1098.16806] | 0.0317 |
| p10 | 6217.19446 | [6024.63205, 6418.79991] | 0.0317 |
| p25 | 6771.41164 | [6561.6837, 6990.98873] | 0.0317 |
| p50 | 7446.97763 | [7216.32569, 7688.46135] | 0.0317 |
| p75 | 8190.18592 | [7936.51492, 8455.76971] | 0.0317 |
| p90 | 8920.96678 | [8644.66163, 9210.24766] | 0.0317 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
