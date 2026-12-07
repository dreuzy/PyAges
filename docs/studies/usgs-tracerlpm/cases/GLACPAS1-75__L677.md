:orphan:

# GLACPAS1-75__L677

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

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
| mean_age | [0.01, 100] | 15.67119 | 15.95473 | 15.97518 | 16.18045 | [15.60504, 64.46068] | 1.50971 |
| model_parameter_1 | [1e-06, 10] | 0.02301 | 0.0204 | 0.02057 | 0.0337 | [0.01324, 4.65558] | 68.86874 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.44 | 0.888 | 4.60289 | 4.54905 | 4.53168 | 4.53063 | 0.10324 |
| SF6 | 4.11516 | 0.41152 | 4.11727 | 4.17915 | 4.11516 | 4.11063 | -2.4195e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.01123 |
| Relative L1 at L1 optimum (%) | 2.06487 |
| Relative L1 at chi-square optimum (%) | 2.15121 |
| Published chi-square | 0.03927 |
| Chi-square at L1 optimum | 0.01066 |
| Chi-square at chi-square optimum | 0.01054 |
| L1 optimum distance from published point | 0.00201 |
| Chi-square optimum distance from published point | 0.00216 |
| Distance between deterministic optima | 0.00014514 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.33982 |
| Minimum bulk ESS | 18.14071 |
| Minimum tail ESS | 30.52369 |
| Mean acceptance rate | 0.60783 |
| Minimum sampled relative L1 (%) | 2.06641 |
| Maximum absolute parameter correlation | 0.99495 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.18045 | [15.60504, 64.46068] | 1.50971 |
| std | 4.19057 | [2.6421, 195.40517] | 22.99963 |
| p10 | 11.43096 | [2.59866, 13.08915] | 0.45886 |
| p25 | 13.22061 | [5.08604, 14.43786] | 0.35368 |
| p50 | 15.5519 | [13.24339, 16.2117] | 0.09543 |
| p75 | 18.55138 | [17.3888, 39.38919] | 0.59296 |
| p90 | 21.7565 | [19.45038, 139.61065] | 2.76148 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
