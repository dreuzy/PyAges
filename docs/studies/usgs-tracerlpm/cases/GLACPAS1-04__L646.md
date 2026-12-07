:orphan:

# GLACPAS1-04__L646

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 19.55138 | 100 | 19.94234 | 88.054 | [69.1581, 97.50007] | 0.16094 |
| model_parameter_1 | [1e-06, 10] | 0.17811 | 5.78909 | 0.18311 | 4.90703 | [3.62991, 5.67904] | 0.2088 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.89342 | 0.58934 | 5.89342 | 5.80053 | 5.89671 | 5.89342 | 0.00558 |
| SF6 | 3.7069 | 0.74138 | 3.7069 | 3.76174 | 3.7069 | 3.7069 | 2.901e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.05564 |
| Relative L1 at L1 optimum (%) | 0.05584 |
| Relative L1 at chi-square optimum (%) | 1.2404e-07 |
| Published chi-square | 0.03032 |
| Chi-square at L1 optimum | 3.1177e-05 |
| Chi-square at chi-square optimum | 6.8074e-17 |
| L1 optimum distance from published point | 0.6936 |
| Chi-square optimum distance from published point | 0.00279 |
| Distance between deterministic optima | 0.69113 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01731 |
| Minimum bulk ESS | 342.94495 |
| Minimum tail ESS | 560.14561 |
| Mean acceptance rate | 0.7227 |
| Minimum sampled relative L1 (%) | 0.10624 |
| Maximum absolute parameter correlation | 0.93575 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 88.054 | [69.1581, 97.50007] | 0.16094 |
| std | 276.61829 | [185.48347, 326.86976] | 0.25556 |
| p10 | 3.12165 | [2.91038, 3.38532] | 0.07607 |
| p25 | 6.10608 | [5.71664, 6.54363] | 0.06772 |
| p50 | 15.83543 | [14.94461, 16.68769] | 0.05504 |
| p75 | 53.16865 | [49.05334, 55.96992] | 0.06504 |
| p90 | 186.20708 | [156.80872, 199.40264] | 0.11437 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
