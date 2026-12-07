:orphan:

# PDBRPAS1-10__L596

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
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.24972 | 10.94004 | 11.30101 | 11.79257 | [11.01808, 34.71954] | 1.00493 |
| model_parameter_1 | [1e-06, 10] | 0.00245 | 2.84e-06 | 1e-06 | 0.06573 | [0.01554, 3.97885] | 30.15067 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.52351 | 0.35235 | 3.55622 | 3.57171 | 3.52351 | 3.52307 | 1.2e-09 |
| SF6 | 5.4385 | 1.33481 | 5.31546 | 5.37671 | 5.44886 | 5.36752 | 0.00776 |
| 14C | 110.33229 | 22.06646 | 105.58203 | 105.39852 | 105.19688 | 105.43054 | -0.23272 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.9758 |
| Relative L1 at L1 optimum (%) | 4.84504 |
| Relative L1 at chi-square optimum (%) | 5.76035 |
| Published chi-square | 0.07085 |
| Chi-square at L1 optimum | 0.05422 |
| Chi-square at chi-square optimum | 0.05217 |
| L1 optimum distance from published point | 0.0022 |
| Chi-square optimum distance from published point | 0.00040183 |
| Distance between deterministic optima | 0.00255 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.20346 |
| Minimum bulk ESS | 22.3102 |
| Minimum tail ESS | 54.90804 |
| Mean acceptance rate | 0.1293 |
| Minimum sampled relative L1 (%) | 5.25415 |
| Maximum absolute parameter correlation | 0.94466 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 11.79257 | [11.01808, 34.71954] | 1.00493 |
| std | 4.34877 | [1.9827, 100.03278] | 11.27332 |
| p10 | 7.13589 | [2.1204, 8.9047] | 0.47536 |
| p25 | 8.89091 | [4.08683, 9.96281] | 0.33045 |
| p50 | 10.98926 | [9.32935, 11.77914] | 0.11146 |
| p75 | 13.98451 | [12.39733, 20.67447] | 0.29594 |
| p90 | 17.37902 | [13.78764, 73.83737] | 1.72765 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
