:orphan:

# BISCPAS1-30__L30

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.04878 | 11.04855 | 11.28513 | 83.45231 | [62.17353, 96.28172] | 0.20436 |
| model_parameter_1 | [1e-06, 10] | 0.08024 | 0.08407 | 0.10137 | 4.90866 | [2.9176, 6.49561] | 0.36446 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.48589 | 0.14859 | 1.48589 | 1.48272 | 1.48589 | 1.48589 | -2.0201e-08 |
| 14C | 93.87043 | 18.77409 | 93.87043 | 93.70401 | 93.70771 | 93.87043 | -0.00867 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.39058 |
| Relative L1 at L1 optimum (%) | 0.17335 |
| Relative L1 at chi-square optimum (%) | 5.4721e-06 |
| Published chi-square | 0.0005335 |
| Chi-square at L1 optimum | 7.5127e-05 |
| Chi-square at chi-square optimum | 6.2412e-14 |
| L1 optimum distance from published point | 0.00027118 |
| Chi-square optimum distance from published point | 0.00224 |
| Distance between deterministic optima | 0.00207 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.0096 |
| Minimum bulk ESS | 610.42125 |
| Minimum tail ESS | 520.91276 |
| Mean acceptance rate | 0.6761 |
| Minimum sampled relative L1 (%) | 1.07287 |
| Maximum absolute parameter correlation | 0.79221 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 83.45231 | [62.17353, 96.28172] | 0.20436 |
| std | 262.32594 | [152.74605, 339.82543] | 0.35658 |
| p10 | 2.99443 | [2.40477, 3.75903] | 0.22613 |
| p25 | 5.8615 | [4.74918, 7.19612] | 0.20873 |
| p50 | 15.23348 | [12.56229, 17.86629] | 0.17409 |
| p75 | 50.6765 | [43.69431, 55.60439] | 0.11751 |
| p90 | 174.01676 | [141.93778, 193.49922] | 0.14815 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
