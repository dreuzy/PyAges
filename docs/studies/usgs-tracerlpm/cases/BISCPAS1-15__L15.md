:orphan:

# BISCPAS1-15__L15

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
| mean_age | [0.01, 100] | 12.40001 | 12.4001 | 12.35197 | 12.30852 | [11.81861, 12.82845] | 0.04102 |
| model_parameter_1 | [1e-06, 10] | 0.16341 | 0.16722 | 0.16946 | 0.17 | [0.14698, 0.19551] | 0.14275 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.49216 | 0.14922 | 1.49223 | 1.48495 | 1.48836 | 1.49214 | -0.02546 |
| 3He(trit) | 1.81 | 0.362 | 1.80992 | 1.78561 | 1.81 | 1.81003 | -2.0166e-09 |
| 14C | 84.18799 | 16.8376 | 84.32633 | 84.15835 | 84.16536 | 84.14129 | -0.00134 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.86574 |
| Relative L1 at L1 optimum (%) | 0.2815 |
| Relative L1 at chi-square optimum (%) | 0.05842 |
| Published chi-square | 0.00688 |
| Chi-square at L1 optimum | 0.00065015 |
| Chi-square at chi-square optimum | 7.7221e-06 |
| L1 optimum distance from published point | 0.00026907 |
| Chi-square optimum distance from published point | 0.00054607 |
| Distance between deterministic optima | 0.00037543 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01372 |
| Minimum bulk ESS | 1301.41925 |
| Minimum tail ESS | 1326.06867 |
| Mean acceptance rate | 0.0618 |
| Minimum sampled relative L1 (%) | 0.1281 |
| Maximum absolute parameter correlation | 0.91579 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 12.30852 | [11.81861, 12.82845] | 0.04102 |
| std | 7.19138 | [6.91594, 7.4548] | 0.03747 |
| p10 | 5.2879 | [4.7724, 5.83146] | 0.10014 |
| p25 | 7.28931 | [6.69466, 7.89084] | 0.08205 |
| p50 | 10.56172 | [9.93988, 11.18979] | 0.05917 |
| p75 | 15.3993 | [14.84671, 15.9839] | 0.03692 |
| p90 | 21.56296 | [21.13978, 21.99651] | 0.01987 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
