:orphan:

# HPAQPAS1-71__L1163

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
| mean_age | [0.01, 100] | 19.52551 | 19.52557 | 19.19473 | 52.93024 | [18.44076, 90.38438] | 0.67961 |
| model_parameter_1 | [1e-06, 10] | 0.14112 | 0.14447 | 0.15692 | 5.67355 | [0.14871, 9.32363] | 0.80857 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.279 | 0.11395 | 2.27923 | 2.2474 | 2.25763 | 2.27881 | -0.18753 |
| 3He(trit) | 9.42 | 1.07 | 9.41846 | 9.28656 | 9.42 | 9.42122 | -1.2237e-08 |
| 14C | 78.59539 | 7.85954 | 78.7096 | 78.70665 | 78.70299 | 78.50013 | 0.01369 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.94475 |
| Relative L1 at L1 optimum (%) | 1.07454 |
| Relative L1 at chi-square optimum (%) | 0.14239 |
| Published chi-square | 0.09266 |
| Chi-square at L1 optimum | 0.03535 |
| Chi-square at chi-square optimum | 0.00015091 |
| L1 optimum distance from published point | 0.00023679 |
| Chi-square optimum distance from published point | 0.00259 |
| Distance between deterministic optima | 0.0025 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.39221 |
| Minimum bulk ESS | 12.6845 |
| Minimum tail ESS | 22.89821 |
| Mean acceptance rate | 0.61627 |
| Minimum sampled relative L1 (%) | 1.60957 |
| Maximum absolute parameter correlation | 0.98998 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 52.93024 | [18.44076, 90.38438] | 0.67961 |
| std | 177.20584 | [10.64455, 388.04627] | 1.06487 |
| p10 | 1.93156 | [1.64136, 8.85491] | 1.86728 |
| p25 | 3.84372 | [3.26063, 11.9981] | 1.13659 |
| p50 | 10.38131 | [8.80356, 17.03279] | 0.39635 |
| p75 | 29.12525 | [23.14263, 36.0166] | 0.22101 |
| p90 | 107.20517 | [32.95609, 151.72194] | 0.55392 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
