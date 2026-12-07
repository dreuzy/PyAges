:orphan:

# PDBRPAS1-51__L626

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
| mean_age | [0.01, 100] | 25.1549 | 25.38753 | 25.41243 | 25.41804 | [24.54002, 88.56759] | 1.25949 |
| model_parameter_1 | [1e-06, 10] | 0.0772 | 0.06359 | 0.0766 | 0.07179 | [0.06147, 2.9593] | 20.1814 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.03135 | 0.40313 | 3.63766 | 3.56986 | 3.46331 | 3.59333 | -1.40906 |
| 3He(trit) | 18.67 | 3.734 | 20.58007 | 20.14227 | 18.67 | 20.76028 | -2.9499e-09 |
| SF6 | 2.55156 | 0.27834 | 2.59662 | 2.64374 | 2.5516 | 2.60152 | 0.00013322 |
| 14C | 122.35783 | 24.47157 | 117.43674 | 117.18501 | 117.42012 | 117.43359 | -0.20177 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 27.17344 |
| Relative L1 at L1 optimum (%) | 18.12756 |
| Relative L1 at chi-square optimum (%) | 28.04369 |
| Published chi-square | 1.62025 |
| Chi-square at L1 optimum | 2.02617 |
| Chi-square at chi-square optimum | 1.56661 |
| L1 optimum distance from published point | 0.00191 |
| Chi-square optimum distance from published point | 0.00182 |
| Distance between deterministic optima | 0.00093665 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.40014 |
| Minimum bulk ESS | 12.86694 |
| Minimum tail ESS | 36.43594 |
| Mean acceptance rate | 0.62843 |
| Minimum sampled relative L1 (%) | 18.20465 |
| Maximum absolute parameter correlation | 0.97692 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 25.41804 | [24.54002, 88.56759] | 1.25949 |
| std | 9.50334 | [8.94793, 217.51773] | 10.9735 |
| p10 | 14.5799 | [5.11377, 15.55541] | 0.35808 |
| p25 | 18.14843 | [9.76752, 19.11442] | 0.25751 |
| p50 | 23.63842 | [21.70018, 24.37771] | 0.05664 |
| p75 | 30.36022 | [29.62737, 67.09336] | 0.61702 |
| p90 | 37.64331 | [37.11883, 204.99945] | 2.22989 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
