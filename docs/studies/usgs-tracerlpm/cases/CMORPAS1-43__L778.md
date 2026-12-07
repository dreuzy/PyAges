:orphan:

# CMORPAS1-43__L778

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
| mean_age | [0.01, 7.8198e+05] | 2.6066e+05 | 2.6012e+05 | 2.6012e+05 | 2.6005e+05 | [2.5245e+05, 2.6734e+05] | 0.02862 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 4.9214e-05 | 9.8429e-06 | 4.9316e-05 | 4.9316e-05 | 4.9214e-05 | 4.9214e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.20623 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 0.00010633 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00068603 |
| Chi-square optimum distance from published point | 0.00068603 |
| Distance between deterministic optima | 3.7218e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00407 |
| Minimum bulk ESS | 1013.67803 |
| Minimum tail ESS | 1033.96173 |
| Mean acceptance rate | 0.72293 |
| Minimum sampled relative L1 (%) | 0.00053972 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2.6005e+05 | [2.5245e+05, 2.6734e+05] | 0.02862 |
| std | 36776 | [35702, 37807] | 0.02862 |
| p10 | 2.1496e+05 | [2.0868e+05, 2.2098e+05] | 0.02862 |
| p25 | 2.3412e+05 | [2.2728e+05, 2.4068e+05] | 0.02862 |
| p50 | 2.5748e+05 | [2.4995e+05, 2.6469e+05] | 0.02862 |
| p75 | 2.8317e+05 | [2.749e+05, 2.9111e+05] | 0.02862 |
| p90 | 3.0844e+05 | [2.9943e+05, 3.1708e+05] | 0.02862 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
