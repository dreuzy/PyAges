:orphan:

# PDBRPAS1-43__L634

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
| c1__mean_age | [0.01, 100] | 5.52263 | 5.56208 | 3.9313 | 38.96216 | [3.21266, 41.41323] | 0.49023 |
| c2__mean_age | [0.01, 149.99983] | 49.99994 | 48.93135 | 40.74949 | 3.81104 | [0.77836, 40.74729] | 5.24384 |
| fraction_component_1 | [0, 1] | 0.86566 | 0.8636 | 0.66516 | 0.46408 | [0.29735, 0.66679] | 0.39804 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.88401 | 0.6884 | 6.87206 | 6.91038 | 6.88344 | 6.82161 | -0.00083256 |
| 3He(trit) | 32.82 | 6.564 | 33.48143 | 33.22217 | 32.76954 | 33.19952 | -0.00769 |
| 14C | 123.08475 | 24.61695 | 107.13573 | 107.02482 | 107.36918 | 114.07773 | -0.6384 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 14.65631 |
| Relative L1 at L1 optimum (%) | 12.93018 |
| Relative L1 at chi-square optimum (%) | 9.38063 |
| Published chi-square | 0.43084 |
| Chi-square at L1 optimum | 0.40762 |
| Chi-square at chi-square optimum | 0.14543 |
| L1 optimum distance from published point | 0.00429 |
| Chi-square optimum distance from published point | 0.12146 |
| Distance between deterministic optima | 0.11919 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.68203 |
| Minimum bulk ESS | 10.44925 |
| Minimum tail ESS | 10.2645 |
| Mean acceptance rate | 0.06913 |
| Minimum sampled relative L1 (%) | 4.77307 |
| Maximum absolute parameter correlation | 0.97955 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.98018 | [14.3957, 19.7667] | 0.15816 |
| std | 18.21079 | [17.08928, 19.36766] | 0.06256 |
| p10 | 2.46544 | [0.57835, 4.01536] | 0.69704 |
| p25 | 2.74189 | [0.65046, 4.43968] | 0.69099 |
| p50 | 3.78866 | [1.37922, 6.30422] | 0.64997 |
| p75 | 37.29529 | [34.80259, 38.24421] | 0.04614 |
| p90 | 43.32728 | [43.02036, 43.63857] | 0.00713 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
