:orphan:

# PDBRPAS1-23__L606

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
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 31.20606 | 31.1918 | 31.50759 | 31.37266 | [31.05534, 71.92919] | 0.65142 |
| model_parameter_1 | [1e-06, 10] | 0.0524 | 0.04407 | 0.05224 | 0.04635 | [0.04107, 0.79827] | 8.16827 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.62696 | 0.3627 | 3.41175 | 3.32883 | 3.2387 | 3.37704 | -1.07049 |
| 3He(trit) | 26.78 | 5.356 | 29.15158 | 28.50032 | 26.78 | 29.48311 | -2.3033e-09 |
| SF6 | 1.62903 | 0.41144 | 1.64557 | 1.68236 | 1.62903 | 1.64566 | -5.3566e-07 |
| 14C | 119.04448 | 23.8089 | 123.86909 | 123.58137 | 123.86618 | 123.88831 | 0.20252 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 21.72812 |
| Relative L1 at L1 optimum (%) | 14.7552 |
| Relative L1 at chi-square optimum (%) | 22.07365 |
| Published chi-square | 0.83191 |
| Chi-square at L1 optimum | 1.18695 |
| Chi-square at chi-square optimum | 0.77253 |
| L1 optimum distance from published point | 0.00059794 |
| Chi-square optimum distance from published point | 0.00213 |
| Distance between deterministic optima | 0.00231 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.50107 |
| Minimum bulk ESS | 12.02801 |
| Minimum tail ESS | 19.56804 |
| Mean acceptance rate | 0.5468 |
| Minimum sampled relative L1 (%) | 14.9721 |
| Maximum absolute parameter correlation | 0.99849 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 31.37266 | [31.05534, 71.92919] | 0.65142 |
| std | 9.50752 | [8.98151, 90.90018] | 4.3081 |
| p10 | 20.39405 | [12.36105, 21.05145] | 0.21306 |
| p25 | 24.40983 | [21.00797, 24.99239] | 0.08161 |
| p50 | 30.04744 | [29.66016, 40.98008] | 0.18837 |
| p75 | 36.67775 | [36.33339, 85.37269] | 0.66852 |
| p90 | 43.85254 | [43.3735, 165.16713] | 1.38867 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
