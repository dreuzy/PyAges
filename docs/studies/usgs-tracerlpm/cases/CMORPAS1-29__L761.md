:orphan:

# CMORPAS1-29__L761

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
| mean_age | [0.01, 9.3662e+05] | 3.1221e+05 | 3.1209e+05 | 3.1209e+05 | 3.1201e+05 | [3.0355e+05, 3.2035e+05] | 0.02693 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 5.9046e-05 | 1.1809e-05 | 5.9069e-05 | 5.9069e-05 | 5.9046e-05 | 5.9046e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.03816 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 3.6404e-06 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00012715 |
| Chi-square optimum distance from published point | 0.00012715 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00254 |
| Minimum bulk ESS | 1140.14333 |
| Minimum tail ESS | 929.17439 |
| Mean acceptance rate | 0.73627 |
| Minimum sampled relative L1 (%) | 0.00092965 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3.1201e+05 | [3.0355e+05, 3.2035e+05] | 0.02693 |
| std | 44125 | [42928, 45305] | 0.02693 |
| p10 | 2.5791e+05 | [2.5091e+05, 2.6481e+05] | 0.02693 |
| p25 | 2.809e+05 | [2.7328e+05, 2.8841e+05] | 0.02693 |
| p50 | 3.0893e+05 | [3.0055e+05, 3.1719e+05] | 0.02693 |
| p75 | 3.3976e+05 | [3.3054e+05, 3.4884e+05] | 0.02693 |
| p90 | 3.7008e+05 | [3.6003e+05, 3.7997e+05] | 0.02693 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
