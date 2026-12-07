:orphan:

# HPAQPAS1-64__L1161

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 131.40044] | 43.80015 | 43.80268 | 43.82651 | 43.98031 | [43.27948, 47.34916] | 0.04627 |
| model_parameter_1 | [1e-06, 10] | 0.00346 | 0.00344 | 0.00348 | 0.00375 | [0.0025, 0.01108] | 1.14183 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.68966 | 0.13448 | 2.68961 | 2.69988 | 2.68965 | 2.68962 | -1.8563e-06 |
| 3He(trit) | 22.93 | 3.41 | 22.94042 | 23.026 | 22.96419 | 22.93648 | 0.01003 |
| 14C | 46.79097 | 4.6791 | 46.68429 | 46.74823 | 46.73816 | 46.73284 | -0.01129 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.89007 |
| Relative L1 at L1 optimum (%) | 0.26196 |
| Relative L1 at chi-square optimum (%) | 0.15371 |
| Published chi-square | 0.00665 |
| Chi-square at L1 optimum | 0.00022789 |
| Chi-square at chi-square optimum | 0.00015804 |
| L1 optimum distance from published point | 1.3693e-05 |
| Chi-square optimum distance from published point | 0.00014188 |
| Distance between deterministic optima | 0.00012824 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.3223 |
| Minimum bulk ESS | 14.61395 |
| Minimum tail ESS | 24.38815 |
| Mean acceptance rate | 0.02093 |
| Minimum sampled relative L1 (%) | 0.23675 |
| Maximum absolute parameter correlation | 0.94669 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 43.98031 | [43.27948, 47.34916] | 0.04627 |
| std | 3.81477 | [3.05378, 7.01253] | 0.51887 |
| p10 | 39.22587 | [38.9022, 39.44913] | 0.00697 |
| p25 | 41.33165 | [41.17655, 42.59206] | 0.01712 |
| p50 | 43.80746 | [43.1782, 46.87359] | 0.04218 |
| p75 | 46.45281 | [45.28591, 51.60659] | 0.06803 |
| p90 | 48.96071 | [47.26805, 56.34387] | 0.09268 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
