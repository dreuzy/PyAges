:orphan:

# CMORPAS1-55__L790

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
| mean_age | [0.01, 16620] | 5539.93389 | 5539.81219 | 5539.81219 | 5541.0521 | [5283.97673, 5814.01088] | 0.04783 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 54.78036 | 5.47804 | 54.78034 | 54.77968 | 54.78036 | 54.78036 | -3.6318e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00124 |
| Relative L1 at L1 optimum (%) | 3.6318e-13 |
| Relative L1 at chi-square optimum (%) | 3.8912e-14 |
| Published chi-square | 1.5469e-08 |
| Chi-square at L1 optimum | 1.319e-27 |
| Chi-square at chi-square optimum | 1.5142e-29 |
| L1 optimum distance from published point | 7.3227e-06 |
| Chi-square optimum distance from published point | 7.3227e-06 |
| Distance between deterministic optima | 1.1601e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00847 |
| Minimum bulk ESS | 1046.49661 |
| Minimum tail ESS | 1423.41013 |
| Mean acceptance rate | 0.73773 |
| Minimum sampled relative L1 (%) | 0.00021118 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5541.0521 | [5283.97673, 5814.01088] | 0.04783 |
| std | 783.6231 | [747.26715, 822.2253] | 0.04783 |
| p10 | 4580.28247 | [4367.7817, 4805.9126] | 0.04783 |
| p25 | 4988.58098 | [4757.13733, 5234.32437] | 0.04783 |
| p50 | 5486.27863 | [5231.74445, 5756.5392] | 0.04783 |
| p75 | 6033.80918 | [5753.87249, 6331.04175] | 0.04783 |
| p90 | 6572.18429 | [6267.26986, 6895.93786] | 0.04783 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
