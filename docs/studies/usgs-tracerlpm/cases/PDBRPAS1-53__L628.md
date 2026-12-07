:orphan:

# PDBRPAS1-53__L628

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
| mean_age | [0.01, 100] | 18.36709 | 19.03854 | 18.54683 | 74.59441 | [18.27275, 95.65727] | 0.5187 |
| model_parameter_1 | [1e-06, 10] | 0.18742 | 0.1486 | 0.18765 | 6.64829 | [0.14316, 9.14059] | 0.67667 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.9279 | 0.39279 | 3.72143 | 3.68003 | 3.55985 | 3.68412 | -0.93701 |
| 3He(trit) | 12.49 | 2.498 | 13.05989 | 12.8412 | 12.49 | 13.15412 | -2.9795e-08 |
| SF6 | 3.8628 | 0.45372 | 3.99371 | 4.05198 | 3.86286 | 4.02096 | 0.0001276 |
| 14C | 125.58928 | 25.11786 | 111.32762 | 111.11544 | 111.71249 | 111.24825 | -0.55247 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 25.54451 |
| Relative L1 at L1 optimum (%) | 20.42091 |
| Relative L1 at chi-square optimum (%) | 27.03691 |
| Published chi-square | 0.92388 |
| Chi-square at L1 optimum | 1.1832 |
| Chi-square at chi-square optimum | 0.90336 |
| L1 optimum distance from published point | 0.00548 |
| Chi-square optimum distance from published point | 0.00127 |
| Distance between deterministic optima | 0.00444 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.50529 |
| Minimum bulk ESS | 11.16617 |
| Minimum tail ESS | 29.92434 |
| Mean acceptance rate | 0.6311 |
| Minimum sampled relative L1 (%) | 20.53747 |
| Maximum absolute parameter correlation | 0.98647 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 74.59441 | [18.27275, 95.65727] | 0.5187 |
| std | 277.11435 | [10.30484, 404.39363] | 0.71106 |
| p10 | 2.17131 | [1.76998, 8.73456] | 1.60378 |
| p25 | 4.30427 | [3.527, 11.78789] | 0.95962 |
| p50 | 11.53785 | [9.59455, 16.76317] | 0.31066 |
| p75 | 34.08541 | [22.9492, 40.56878] | 0.25846 |
| p90 | 138.73086 | [32.43723, 165.47132] | 0.47947 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
