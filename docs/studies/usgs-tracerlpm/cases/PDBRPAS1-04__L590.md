:orphan:

# PDBRPAS1-04__L590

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
| mean_age | [0.01, 100] | 13.6043 | 14.35636 | 13.76615 | 39.6484 | [13.40984, 55.1321] | 0.52615 |
| model_parameter_1 | [1e-06, 10] | 0.40663 | 0.3071 | 0.40572 | 7.46211 | [0.33014, 9.59081] | 0.62051 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.34169 | 0.43417 | 4.19466 | 4.15898 | 3.98927 | 4.15245 | -0.81171 |
| 3He(trit) | 9.34 | 1.868 | 9.5535 | 9.40807 | 9.34 | 9.60716 | -6.3472e-09 |
| SF6 | 4.92789 | 0.55561 | 5.08379 | 5.15946 | 4.92789 | 5.12934 | 5.7291e-07 |
| 14C | 119.39123 | 23.87825 | 107.58146 | 107.35939 | 108.03777 | 107.46154 | -0.47547 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 19.71393 |
| Relative L1 at L1 optimum (%) | 17.62656 |
| Relative L1 at chi-square optimum (%) | 21.29898 |
| Published chi-square | 0.60603 |
| Chi-square at L1 optimum | 0.88495 |
| Chi-square at chi-square optimum | 0.59149 |
| L1 optimum distance from published point | 0.00882 |
| Chi-square optimum distance from published point | 0.00115 |
| Distance between deterministic optima | 0.00813 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.40556 |
| Minimum bulk ESS | 12.63125 |
| Minimum tail ESS | 52.76068 |
| Mean acceptance rate | 0.61433 |
| Minimum sampled relative L1 (%) | 17.7171 |
| Maximum absolute parameter correlation | 0.96407 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 39.6484 | [13.40984, 55.1321] | 0.52615 |
| std | 156.1261 | [11.59052, 237.80856] | 0.72447 |
| p10 | 1.1449 | [0.87761, 4.32726] | 1.50653 |
| p25 | 2.28368 | [1.74841, 6.56515] | 1.0546 |
| p50 | 6.21329 | [4.75881, 10.75289] | 0.48236 |
| p75 | 18.15338 | [16.60979, 22.34308] | 0.15791 |
| p90 | 71.06016 | [28.03037, 93.30667] | 0.4593 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
