:orphan:

# SECPPASG-BW-12__L484

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 74933] | 24978 | 24983 | 24983 | 27802 | [27410, 28211] | 0.01441 |
| fraction_component_1 | [0, 1] | 0.02432 | 0.02479 | 0.02479 | 0.02477 | [0.02405, 0.02547] | 0.0287 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.10345 | 0.01552 | 0.10345 | 0.10147 | 0.10345 | 0.10345 | -1.5025e-13 |
| 14C | 8.16579 | 1.63316 | 8.16579 | 8.16524 | 8.16579 | 8.16579 | -5.3873e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.91778 |
| Relative L1 at L1 optimum (%) | 1.1e-10 |
| Relative L1 at chi-square optimum (%) | 5.2783e-11 |
| Published chi-square | 0.01623 |
| Chi-square at L1 optimum | 2.9045e-23 |
| Chi-square at chi-square optimum | 5.1747e-24 |
| L1 optimum distance from published point | 0.00033799 |
| Chi-square optimum distance from published point | 0.00033799 |
| Distance between deterministic optima | 5.7913e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00599 |
| Minimum bulk ESS | 1836.15521 |
| Minimum tail ESS | 2057.34225 |
| Mean acceptance rate | 0.00053333 |
| Minimum sampled relative L1 (%) | 0.09372 |
| Maximum absolute parameter correlation | 0.2784 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 27113 | [26742, 27509] | 0.01414 |
| std | 5808.10082 | [5699.25508, 5919.49603] | 0.01896 |
| p10 | 22525 | [22216, 22853] | 0.01413 |
| p25 | 24815 | [24470, 25178] | 0.01426 |
| p50 | 27404 | [27021, 27806] | 0.01433 |
| p75 | 30190 | [29767, 30633] | 0.01435 |
| p90 | 32910 | [32447, 33393] | 0.01437 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
