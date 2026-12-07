:orphan:

# PDBRPAS1-33__L632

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
| c1__mean_age | [0.01, 100] | 12.46213 | 12.12352 | 4.09001 | 10.34001 | [3.25824, 36.63139] | 1.61379 |
| c2__mean_age | [0.01, 149.99977] | 49.99992 | 49.87298 | 33.8347 | 33.56397 | [4.9919, 36.28775] | 0.46621 |
| fraction_component_1 | [0, 1] | 0.92488 | 0.92528 | 0.26797 | 0.40789 | [0.23497, 0.71668] | 0.59049 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.77429 | 0.47743 | 4.74967 | 4.72064 | 4.77429 | 4.75926 | -4.729e-12 |
| 3He(trit) | 21.04 | 4.208 | 21.40366 | 21.25863 | 21.03998 | 21.21997 | -5.3165e-06 |
| 14C | 130.63998 | 26.128 | 108.95939 | 108.82617 | 108.62412 | 120.21388 | -0.84262 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 18.86065 |
| Relative L1 at L1 optimum (%) | 16.85242 |
| Relative L1 at chi-square optimum (%) | 9.15103 |
| Published chi-square | 0.71236 |
| Chi-square at L1 optimum | 0.71 |
| Chi-square at chi-square optimum | 0.16205 |
| L1 optimum distance from published point | 0.00203 |
| Chi-square optimum distance from published point | 0.38737 |
| Distance between deterministic optima | 0.38727 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.2601 |
| Minimum bulk ESS | 17.12443 |
| Minimum tail ESS | 38.97326 |
| Mean acceptance rate | 0.13357 |
| Minimum sampled relative L1 (%) | 7.94584 |
| Maximum absolute parameter correlation | 0.84432 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 24.54404 | [20.22353, 26.47748] | 0.1274 |
| std | 13.79397 | [12.46232, 14.51098] | 0.07426 |
| p10 | 6.1882 | [1.97999, 9.88864] | 0.63901 |
| p25 | 9.13549 | [4.91206, 25.46482] | 1.12489 |
| p50 | 30.55622 | [11.35803, 31.48627] | 0.32936 |
| p75 | 35.36588 | [34.12688, 35.61195] | 0.021 |
| p90 | 39.41273 | [38.8685, 40.18077] | 0.01665 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
