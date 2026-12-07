:orphan:

# PDBRPAS1-18__L631

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 5.36909 | 5.51042 | 4.02992 | 4.88579 | [0.6562, 38.05267] | 3.82707 |
| c2__mean_age | [0.01, 149.79605] | 49.93202 | 49.5798 | 38.77202 | 35.59806 | [0.67523, 38.94934] | 0.53759 |
| fraction_component_1 | [0, 1] | 0.92773 | 0.93356 | 0.76172 | 0.54386 | [0.28529, 0.76835] | 0.44411 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.39498 | 0.5395 | 5.4632 | 5.51184 | 5.39623 | 5.37712 | 0.00232 |
| 3He(trit) | 14.81 | 2.962 | 16.14921 | 16.04673 | 14.81 | 14.85186 | -2.1862e-11 |
| 14C | 113.0593 | 22.61186 | 104.65093 | 104.50619 | 104.39943 | 109.41279 | -0.38298 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 18.08173 |
| Relative L1 at L1 optimum (%) | 7.68276 |
| Relative L1 at chi-square optimum (%) | 3.83903 |
| Published chi-square | 0.36432 |
| Chi-square at L1 optimum | 0.14668 |
| Chi-square at chi-square optimum | 0.0273 |
| L1 optimum distance from published point | 0.00372 |
| Chi-square optimum distance from published point | 0.10534 |
| Distance between deterministic optima | 0.10794 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.43421 |
| Minimum bulk ESS | 13.15468 |
| Minimum tail ESS | 28.45375 |
| Mean acceptance rate | 0.0257 |
| Minimum sampled relative L1 (%) | 0.51545 |
| Maximum absolute parameter correlation | 0.96068 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14.58949 | [11.21423, 16.34091] | 0.1757 |
| std | 17.21223 | [14.70722, 17.9372] | 0.09383 |
| p10 | 1.36988 | [0.29602, 3.8871] | 1.31073 |
| p25 | 1.5156 | [0.33128, 4.2689] | 1.29903 |
| p50 | 1.79649 | [0.44204, 4.87709] | 1.23437 |
| p75 | 33.96566 | [5.13385, 34.65547] | 0.43458 |
| p90 | 39.46847 | [39.13882, 39.72379] | 0.00741 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
