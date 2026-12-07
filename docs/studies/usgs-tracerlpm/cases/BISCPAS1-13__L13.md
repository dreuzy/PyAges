:orphan:

# BISCPAS1-13__L13

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 20.26998 | 21.23518 | 19.99807 | 20.08737 | [19.20857, 21.17816] | 0.04903 |
| model_parameter_1 | [1e-06, 10] | 0.037 | 1e-06 | 0.04381 | 0.04208 | [0.0183, 0.05514] | 0.43776 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.1442 | 0.11442 | 1.14475 | 1.13013 | 1.14188 | 1.1446 | -0.02029 |
| 3He(trit) | 2.63 | 0.526 | 2.62812 | 2.58603 | 2.63 | 2.62876 | -5.3964e-10 |
| 14C | 87.53972 | 17.50794 | 88.5607 | 88.37348 | 88.67274 | 88.27458 | 0.06471 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.8538 |
| Relative L1 at L1 optimum (%) | 1.49716 |
| Relative L1 at chi-square optimum (%) | 0.92197 |
| Published chi-square | 0.02437 |
| Chi-square at L1 optimum | 0.0046 |
| Chi-square at chi-square optimum | 0.00178 |
| L1 optimum distance from published point | 0.00731 |
| Chi-square optimum distance from published point | 0.00198 |
| Distance between deterministic optima | 0.00928 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01288 |
| Minimum bulk ESS | 925.31418 |
| Minimum tail ESS | 1096.1345 |
| Mean acceptance rate | 0.0137 |
| Minimum sampled relative L1 (%) | 0.93671 |
| Maximum absolute parameter correlation | 0.89647 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20.08737 | [19.20857, 21.17816] | 0.04903 |
| std | 5.81831 | [4.05755, 6.40736] | 0.20193 |
| p10 | 13.39726 | [12.04171, 16.39156] | 0.16234 |
| p25 | 15.90213 | [14.64518, 18.37528] | 0.11728 |
| p50 | 19.26657 | [18.24306, 20.8227] | 0.06695 |
| p75 | 23.26422 | [22.44812, 23.84307] | 0.02998 |
| p90 | 27.66948 | [26.40854, 28.08197] | 0.03024 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
