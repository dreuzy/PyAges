:orphan:

# BISCPAS1-26__L26

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.77734 | 11.20126 | 11.36042 | 29.7886 | [13.15659, 44.69221] | 0.52932 |
| model_parameter_1 | [1e-06, 10] | 0.6915 | 0.75137 | 0.7668 | 5.76468 | [1.16963, 9.02898] | 0.68168 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.81505 | 0.1815 | 1.81523 | 1.80963 | 1.81505 | 1.81506 | 9.3191e-09 |
| SF6 | 6.2852 | 1.25704 | 6.26202 | 6.33432 | 6.2852 | 6.26415 | -1.5431e-12 |
| 14C | 95.69267 | 19.13853 | 93.76684 | 93.60249 | 93.7392 | 93.79385 | -0.10207 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.26422 |
| Relative L1 at L1 optimum (%) | 2.04139 |
| Relative L1 at chi-square optimum (%) | 2.31987 |
| Published chi-square | 0.01435 |
| Chi-square at L1 optimum | 0.01042 |
| Chi-square at chi-square optimum | 0.01012 |
| L1 optimum distance from published point | 0.00519 |
| Chi-square optimum distance from published point | 0.00673 |
| Distance between deterministic optima | 0.00157 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.04809 |
| Minimum bulk ESS | 127.366 |
| Minimum tail ESS | 600.6265 |
| Mean acceptance rate | 0.71633 |
| Minimum sampled relative L1 (%) | 2.13037 |
| Maximum absolute parameter correlation | 0.93799 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 29.7886 | [13.15659, 44.69221] | 0.52932 |
| std | 102.2923 | [20.1922, 185.44773] | 0.80776 |
| p10 | 0.99978 | [0.79224, 1.69695] | 0.45246 |
| p25 | 1.97129 | [1.57014, 3.01263] | 0.36587 |
| p50 | 5.19567 | [4.20394, 6.40286] | 0.21161 |
| p75 | 16.38591 | [13.91846, 19.88553] | 0.18208 |
| p90 | 59.88082 | [31.37777, 79.07591] | 0.39828 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
