:orphan:

# PDBRPAS1-42__L635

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
| c1__mean_age | [0.01, 100] | 9.71809 | 8.74736 | 5.64998 | 10.35353 | [3.59875, 40.26224] | 1.77058 |
| c2__mean_age | [0.01, 149.99977] | 49.99992 | 44.98915 | 39.53526 | 38.40019 | [4.60301, 41.10062] | 0.47523 |
| fraction_component_1 | [0, 1] | 0.82174 | 0.75926 | 0.44844 | 0.52057 | [0.37101, 0.65765] | 0.27531 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.38871 | 0.63887 | 6.36561 | 6.28185 | 6.39451 | 6.38871 | 0.00908 |
| 3He(trit) | 43.78 | 8.756 | 44.77269 | 44.3738 | 43.78 | 43.78 | 3.4503e-08 |
| 14C | 121.97163 | 24.39433 | 111.02761 | 110.9425 | 113.74779 | 121.97164 | -0.33712 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 12.07138 |
| Relative L1 at L1 optimum (%) | 6.83319 |
| Relative L1 at chi-square optimum (%) | 1.087e-05 |
| Published chi-square | 0.23699 |
| Chi-square at L1 optimum | 0.11373 |
| Chi-square at chi-square optimum | 2.4617e-13 |
| L1 optimum distance from published point | 0.04129 |
| Chi-square optimum distance from published point | 0.22051 |
| Distance between deterministic optima | 0.18156 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.32597 |
| Minimum bulk ESS | 17.75931 |
| Minimum tail ESS | 42.31905 |
| Mean acceptance rate | 0.09963 |
| Minimum sampled relative L1 (%) | 0.2615 |
| Maximum absolute parameter correlation | 0.9668 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23.6757 | [20.02611, 26.03286] | 0.12685 |
| std | 17.19695 | [16.00187, 18.1447] | 0.0623 |
| p10 | 5.41517 | [2.32212, 7.53954] | 0.48174 |
| p25 | 6.13607 | [2.72962, 8.47719] | 0.46834 |
| p50 | 30.81584 | [8.50275, 34.33022] | 0.41906 |
| p75 | 39.72809 | [38.38646, 39.9685] | 0.01991 |
| p90 | 44.61229 | [44.22817, 45.31756] | 0.01221 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
