:orphan:

# CMORPAS1-56__L791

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
| mean_age | [0.01, 18111] | 6037.00178 | 6036.75287 | 6036.75287 | 6040.97702 | [5876.51288, 6208.63863] | 0.02749 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 1.1421e-06 | 2.2843e-07 | 1.1427e-06 | 1.1422e-06 | 1.1421e-06 | 1.1421e-06 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00412 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 4.2502e-08 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 1.3743e-05 |
| Chi-square optimum distance from published point | 1.3743e-05 |
| Distance between deterministic optima | 5.0218e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00257 |
| Minimum bulk ESS | 1174.14493 |
| Minimum tail ESS | 1235.1669 |
| Mean acceptance rate | 0.7469 |
| Minimum sampled relative L1 (%) | 9.4836e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6040.97702 | [5876.51288, 6208.63863] | 0.02749 |
| std | 854.32316 | [831.06442, 878.0341] | 0.02749 |
| p10 | 4993.52481 | [4857.57731, 5132.11538] | 0.02749 |
| p25 | 5438.66084 | [5290.59461, 5589.60573] | 0.02749 |
| p50 | 5981.26177 | [5818.42336, 6147.26604] | 0.02749 |
| p75 | 6578.19164 | [6399.10196, 6760.76313] | 0.02749 |
| p90 | 7165.14004 | [6970.07083, 7364.00173] | 0.02749 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
