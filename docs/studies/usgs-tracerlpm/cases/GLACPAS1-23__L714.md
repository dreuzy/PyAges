:orphan:

# GLACPAS1-23__L714

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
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
| model_parameter_1 | [1e-06, 11.14905] | 2.02981 | 2.02578 | 2.02578 | 5.77635 | [1.9768, 9.74708] | 0.67259 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 58 | 5.8 | 58 | 57.99862 | 58 | 58 | 6.4303e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00238 |
| Relative L1 at L1 optimum (%) | 6.4303e-10 |
| Relative L1 at chi-square optimum (%) | 9.4344e-09 |
| Published chi-square | 5.6628e-08 |
| Chi-square at L1 optimum | 4.1349e-21 |
| Chi-square at chi-square optimum | 8.9009e-19 |
| L1 optimum distance from published point | 0.00036138 |
| Chi-square optimum distance from published point | 0.00036138 |
| Distance between deterministic optima | 1.3646e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01214 |
| Minimum bulk ESS | 754.00782 |
| Minimum tail ESS | 2371.13 |
| Mean acceptance rate | 0.90317 |
| Minimum sampled relative L1 (%) | 5.5921e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5000 | [5000, 5000] | 0 |
| std | 737.8602 | [465.24279, 1679.65634] | 0.82293 |
| p10 | 4339.88113 | [3497.31311, 4583.77543] | 0.12517 |
| p25 | 4474.40895 | [3803.55067, 4668.59922] | 0.09667 |
| p50 | 4773.58552 | [4484.59272, 4857.23894] | 0.03903 |
| p75 | 5285.03123 | [5179.72066, 5648.84177] | 0.04438 |
| p90 | 5961.12569 | [5606.01832, 7187.89532] | 0.13268 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
