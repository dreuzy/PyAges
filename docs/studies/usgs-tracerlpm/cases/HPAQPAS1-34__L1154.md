:orphan:

# HPAQPAS1-34__L1154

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
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 14.22235 | 14.55805 | 14.1517 | 44.54763 | [13.84428, 86.23925] | 0.81256 |
| model_parameter_1 | [1e-06, 10] | 0.02869 | 0.02725 | 0.03558 | 4.48537 | [0.02206, 9.3985] | 1.04523 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.61755 | 0.23088 | 4.61757 | 4.53203 | 4.61755 | 4.61755 | -4.3161e-08 |
| SF6 | 4.82607 | 4.3011e+09 | 1.40068 | 4.90285 | 4.82663 | 4.92141 | 1.2947e-13 |
| 14C | 91.32911 | 9.13291 | 91.32911 | 91.28345 | 91.61671 | 91.32915 | 0.03149 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.49292 |
| Relative L1 at L1 optimum (%) | 0.32644 |
| Relative L1 at chi-square optimum (%) | 1.97557 |
| Published chi-square | 0.13723 |
| Chi-square at L1 optimum | 0.0009916 |
| Chi-square at chi-square optimum | 2.2742e-11 |
| L1 optimum distance from published point | 0.00238 |
| Chi-square optimum distance from published point | 0.00069796 |
| Distance between deterministic optima | 0.00293 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.48562 |
| Minimum bulk ESS | 11.18755 |
| Minimum tail ESS | 32.39746 |
| Mean acceptance rate | 0.61217 |
| Minimum sampled relative L1 (%) | 0.33862 |
| Maximum absolute parameter correlation | 0.98995 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 44.54763 | [13.84428, 86.23925] | 0.81256 |
| std | 136.29096 | [3.12091, 370.83969] | 1.34902 |
| p10 | 2.05485 | [1.58152, 10.99509] | 2.29057 |
| p25 | 4.03227 | [3.15241, 12.47099] | 1.1555 |
| p50 | 10.62796 | [8.56846, 14.39718] | 0.27422 |
| p75 | 24.88559 | [16.11833, 34.88295] | 0.37702 |
| p90 | 92.7923 | [18.75142, 145.77666] | 0.68446 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
