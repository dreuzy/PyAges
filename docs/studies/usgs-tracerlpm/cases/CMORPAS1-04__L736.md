:orphan:

# CMORPAS1-04__L736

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
| mean_age | [0.01, 1.2129e+05] | 40429 | 40417 | 40417 | 40458 | [39393, 41560] | 0.02677 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 9.4677e-06 | 1.8935e-06 | 9.4711e-06 | 9.4705e-06 | 9.4677e-06 | 9.4677e-06 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.02936 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 2.1551e-06 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 9.784e-05 |
| Chi-square optimum distance from published point | 9.784e-05 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00461 |
| Minimum bulk ESS | 1183.51 |
| Minimum tail ESS | 1324.29675 |
| Mean acceptance rate | 0.74547 |
| Minimum sampled relative L1 (%) | 2.1424e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 40458 | [39393, 41560] | 0.02677 |
| std | 5721.62796 | [5571.0701, 5877.43327] | 0.02677 |
| p10 | 33443 | [32563, 34354] | 0.02677 |
| p25 | 36424 | [35466, 37416] | 0.02677 |
| p50 | 40058 | [39004, 41149] | 0.02677 |
| p75 | 44056 | [42897, 45256] | 0.02677 |
| p90 | 47987 | [46724, 49294] | 0.02677 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
