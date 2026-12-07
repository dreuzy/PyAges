:orphan:

# SECPPASG-BW-22__L470

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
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
| mean_age | [0.01, 100] | 22.73041 | 23.08525 | 23.08525 | 81.42645 | [23.02153, 97.25558] | 0.45584 |
| model_parameter_1 | [1e-06, 10] | 0.02745 | 0.03076 | 0.03076 | 2.19065 | [0.02775, 2.82586] | 0.63865 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.33542 | 0.11677 | 2.33543 | 2.30071 | 2.33542 | 2.33542 | -8.6189e-08 |
| SF6 | 2.61082 | 1.04278 | 2.61082 | 2.66469 | 2.61082 | 2.61082 | -6.7524e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.54971 |
| Relative L1 at L1 optimum (%) | 3.1279e-06 |
| Relative L1 at chi-square optimum (%) | 2.0752e-05 |
| Published chi-square | 0.09103 |
| Chi-square at L1 optimum | 1.1988e-14 |
| Chi-square at chi-square optimum | 3.2456e-13 |
| L1 optimum distance from published point | 0.00252 |
| Chi-square optimum distance from published point | 0.00252 |
| Distance between deterministic optima | 1.5206e-08 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.49243 |
| Minimum bulk ESS | 11.15465 |
| Minimum tail ESS | 47.39368 |
| Mean acceptance rate | 0.62183 |
| Minimum sampled relative L1 (%) | 0.19997 |
| Maximum absolute parameter correlation | 0.99674 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 81.42645 | [23.02153, 97.25558] | 0.45584 |
| std | 171.26108 | [5.45794, 231.11802] | 0.65882 |
| p10 | 6.1882 | [5.68166, 16.77996] | 0.89673 |
| p25 | 11.6116 | [10.79953, 19.28893] | 0.36556 |
| p50 | 25.92413 | [22.37814, 27.38301] | 0.09653 |
| p75 | 73.49129 | [26.24446, 79.99534] | 0.3657 |
| p90 | 196.48069 | [30.24033, 229.64827] | 0.50745 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
