:orphan:

# HPAQPAS1-77__L1165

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
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 14.25645 | 14.25665 | 14.21756 | 13.76452 | [7.73708, 88.1663] | 2.92161 |
| model_parameter_1 | [1e-06, 10] | 0.09524 | 0.10595 | 0.10665 | 0.24604 | [0.08748, 8.11067] | 16.3044 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.33856 | 0.11693 | 2.33856 | 2.29832 | 2.33856 | 2.33856 | -1.9733e-09 |
| 14C | 74.20269 | 7.42027 | 74.20269 | 74.16985 | 74.22464 | 74.20269 | 0.00296 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.76484 |
| Relative L1 at L1 optimum (%) | 0.02958 |
| Relative L1 at chi-square optimum (%) | 8.065e-06 |
| Published chi-square | 0.11844 |
| Chi-square at L1 optimum | 8.75e-06 |
| Chi-square at chi-square optimum | 5.7359e-13 |
| L1 optimum distance from published point | 0.00075734 |
| Chi-square optimum distance from published point | 0.0008524 |
| Distance between deterministic optima | 0.00028078 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 6000 |
| Retained draws represented here | 28806 |
| Maximum R-hat | 1.08606 |
| Minimum bulk ESS | 76.15803 |
| Minimum tail ESS | 512.97943 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.34793 |
| Maximum absolute parameter correlation | 0.84348 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13.76452 | [7.73708, 88.1663] | 2.92161 |
| std | 7.07273 | [4.30024, 320.94366] | 22.3848 |
| p10 | 3.08539 | [1.58202, 7.17502] | 0.90637 |
| p25 | 4.80698 | [2.94806, 9.26966] | 0.65754 |
| p50 | 9.39276 | [5.43567, 13.8206] | 0.44635 |
| p75 | 16.70709 | [9.26988, 42.84014] | 1.00467 |
| p90 | 22.58468 | [13.06633, 162.30371] | 3.30395 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
