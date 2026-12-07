:orphan:

# CMORPAS1-51__L786

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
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
| mean_age | [0.01, 100] | 19.30988 | 20.24352 | 20.29747 | 67.62216 | [20.21304, 95.38283] | 0.55581 |
| model_parameter_1 | [1e-06, 10] | 0.00107 | 0.09751 | 0.09897 | 2.92733 | [0.0905, 4.58036] | 0.76689 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.29781 | 0.52978 | 4.71554 | 4.69625 | 5.29781 | 5.32125 | -1.4255e-08 |
| SF6 | 3.48297 | 0.15224 | 3.48358 | 3.5019 | 3.48291 | 3.47647 | -0.00040337 |
| 14C | 86.28795 | 8.6288 | 77.6908 | 77.65078 | 79.03754 | 79.0766 | -0.84026 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 21.90813 |
| Relative L1 at L1 optimum (%) | 8.40434 |
| Relative L1 at chi-square optimum (%) | 8.98652 |
| Published chi-square | 2.30673 |
| Chi-square at L1 optimum | 0.70603 |
| Chi-square at chi-square optimum | 0.70223 |
| L1 optimum distance from published point | 0.00949 |
| Chi-square optimum distance from published point | 0.00983 |
| Distance between deterministic optima | 0.00039512 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.33829 |
| Minimum bulk ESS | 13.93301 |
| Minimum tail ESS | 35.77415 |
| Mean acceptance rate | 0.6133 |
| Minimum sampled relative L1 (%) | 8.56108 |
| Maximum absolute parameter correlation | 0.9945 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 67.62216 | [20.21304, 95.38283] | 0.55581 |
| std | 164.62841 | [8.70443, 288.19841] | 0.84886 |
| p10 | 4.08587 | [3.54438, 11.3471] | 0.95484 |
| p25 | 7.8364 | [6.90725, 14.48447] | 0.48346 |
| p50 | 18.50015 | [17.60901, 19.24623] | 0.04425 |
| p75 | 53.71223 | [24.66537, 61.00474] | 0.33828 |
| p90 | 158.75239 | [31.90733, 206.40947] | 0.5496 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
