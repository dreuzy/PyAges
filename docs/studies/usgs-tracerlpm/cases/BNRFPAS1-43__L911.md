:orphan:

# BNRFPAS1-43__L911

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 9.38462 | 9.385 | 9.38553 | 9.39768 | [9.14694, 9.64282] | 0.02638 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 78.76401 | 3.9382 | 78.8192 | 78.68697 | 78.68715 | 78.68741 | -0.01952 |
| 4He | 2.3852e-09 | 1.1926e-10 | 2.3957e-09 | 2.3851e-09 | 2.3852e-09 | 2.3853e-09 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.10186 |
| Relative L1 at L1 optimum (%) | 0.09758 |
| Relative L1 at chi-square optimum (%) | 0.10287 |
| Published chi-square | 0.00038335 |
| Chi-square at L1 optimum | 0.00038086 |
| Chi-square at chi-square optimum | 0.0003796 |
| L1 optimum distance from published point | 3.7999e-06 |
| Chi-square optimum distance from published point | 9.0703e-06 |
| Distance between deterministic optima | 5.2704e-06 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00322 |
| Minimum bulk ESS | 891.2017 |
| Minimum tail ESS | 808.79225 |
| Mean acceptance rate | 0.74493 |
| Minimum sampled relative L1 (%) | 0.09815 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 9.39768 | [9.14694, 9.64282] | 0.02638 |
| std | 1.32903 | [1.29357, 1.3637] | 0.02638 |
| p10 | 7.7682 | [7.56094, 7.97084] | 0.02638 |
| p25 | 8.46068 | [8.23494, 8.68138] | 0.02638 |
| p50 | 9.30478 | [9.05652, 9.5475] | 0.02638 |
| p75 | 10.2334 | [9.96036, 10.50034] | 0.02638 |
| p90 | 11.14649 | [10.84909, 11.43725] | 0.02638 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
