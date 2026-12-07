:orphan:

# METXPAS1-48__L365

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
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
| c2__mean_age | [0.01, 10563] | 3521.02158 | 3520.87629 | 3520.87629 | 3713.01031 | [3413.33613, 4044.43478] | 0.08498 |
| fraction_component_1 | [0, 1] | 0.03666 | 0.03765 | 0.03765 | 0.03763 | [0.03649, 0.03878] | 0.03044 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.1442 | 0.01442 | 0.1442 | 0.14038 | 0.1442 | 0.1442 | 9.239e-14 |
| 14C | 66.62155 | 6.66216 | 66.62155 | 66.61706 | 66.62155 | 66.62155 | 8.5323e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.65366 |
| Relative L1 at L1 optimum (%) | 1.0092e-12 |
| Relative L1 at chi-square optimum (%) | 1.8067e-11 |
| Published chi-square | 0.07006 |
| Chi-square at L1 optimum | 8.6087e-27 |
| Chi-square at chi-square optimum | 3.2642e-24 |
| L1 optimum distance from published point | 0.00070483 |
| Chi-square optimum distance from published point | 0.00070483 |
| Distance between deterministic optima | 1.33e-13 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00779 |
| Minimum bulk ESS | 1740.69705 |
| Minimum tail ESS | 1834.54091 |
| Mean acceptance rate | 0.00523 |
| Minimum sampled relative L1 (%) | 0.09664 |
| Maximum absolute parameter correlation | 0.01426 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3573.5251 | [3284.63209, 3891.86928] | 0.08496 |
| std | 874.41896 | [801.48613, 952.67347] | 0.08645 |
| p10 | 2970.31688 | [2729.73063, 3234.7671] | 0.08501 |
| p25 | 3299.03342 | [3032.47846, 3591.70002] | 0.08476 |
| p50 | 3651.57267 | [3355.47163, 3976.15294] | 0.08499 |
| p75 | 4026.28926 | [3699.98644, 4384.9196] | 0.08506 |
| p90 | 4390.69485 | [4035.19099, 4782.10719] | 0.08506 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
