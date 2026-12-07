:orphan:

# CMORPAS1-17__L749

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
| mean_age | [0.01, 2.6351e+05] | 87835 | 87826 | 87826 | 87797 | [85387, 90123] | 0.02697 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 3.019e-05 | 6.0381e-06 | 3.0194e-05 | 3.0193e-05 | 3.019e-05 | 3.019e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.01026 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 2.6337e-07 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 3.4209e-05 |
| Chi-square optimum distance from published point | 3.4209e-05 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00721 |
| Minimum bulk ESS | 1113.68217 |
| Minimum tail ESS | 1028.41444 |
| Mean acceptance rate | 0.7403 |
| Minimum sampled relative L1 (%) | 0.00022062 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 87797 | [85387, 90123] | 0.02697 |
| std | 12416 | [12076, 12745] | 0.02697 |
| p10 | 72574 | [70582, 74497] | 0.02697 |
| p25 | 79044 | [76873, 81138] | 0.02697 |
| p50 | 86930 | [84543, 89233] | 0.02697 |
| p75 | 95605 | [92980, 98138] | 0.02697 |
| p90 | 1.0414e+05 | [1.0128e+05, 1.0689e+05] | 0.02697 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
