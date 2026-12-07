:orphan:

# PDBRPAS1-48__L623

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 17.67775 | 18.12071 | 17.99715 | 18.92152 | [17.44765, 91.89356] | 1.96723 |
| model_parameter_1 | [1e-06, 10] | 0.07466 | 0.08347 | 0.08301 | 0.11119 | [0.05558, 5.49028] | 24.43852 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.19436 | 0.41944 | 4.19349 | 4.15214 | 4.19436 | 4.1934 | -4.3895e-08 |
| SF6 | 3.91474 | 1.62583 | 3.93539 | 3.99114 | 3.91487 | 3.9389 | 7.7903e-05 |
| 14C | 109.60645 | 21.92129 | 110.44199 | 110.24121 | 110.69875 | 110.58885 | 0.04983 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.53709 |
| Relative L1 at L1 optimum (%) | 0.9998 |
| Relative L1 at chi-square optimum (%) | 1.53611 |
| Published chi-square | 0.01318 |
| Chi-square at L1 optimum | 0.00248 |
| Chi-square at chi-square optimum | 0.00223 |
| L1 optimum distance from published point | 0.00319 |
| Chi-square optimum distance from published point | 0.00233 |
| Distance between deterministic optima | 0.00087434 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.2359 |
| Minimum bulk ESS | 18.8892 |
| Minimum tail ESS | 92.71644 |
| Mean acceptance rate | 0.68197 |
| Minimum sampled relative L1 (%) | 1.19965 |
| Maximum absolute parameter correlation | 0.99209 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18.92152 | [17.44765, 91.89356] | 1.96723 |
| std | 8.66949 | [5.88803, 303.39149] | 17.15807 |
| p10 | 8.9278 | [2.84523, 11.21528] | 0.46876 |
| p25 | 11.75475 | [5.57956, 13.65482] | 0.34349 |
| p50 | 16.29398 | [14.55186, 17.36553] | 0.08634 |
| p75 | 23.00809 | [20.52857, 52.2971] | 0.69038 |
| p90 | 29.982 | [25.57676, 188.21972] | 2.71234 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
