:orphan:

# PDBRPAS1-17__L603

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
| mean_age | [0.01, 100] | 9.71311 | 10.01683 | 10.6347 | 12.14237 | [10.11766, 55.01028] | 1.84859 |
| model_parameter_1 | [1e-06, 10] | 0.001 | 1e-06 | 0.18469 | 0.35797 | [0.12254, 8.44177] | 11.62006 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.96865 | 0.39687 | 3.939 | 3.85722 | 3.96865 | 3.9799 | -4.8342e-09 |
| SF6 | 5.70373 | 0.78673 | 5.64695 | 5.71474 | 5.64246 | 5.62242 | -0.07788 |
| 14C | 124.101 | 24.8202 | 104.58867 | 104.39254 | 104.58724 | 105.2164 | -0.7862 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 18.88187 |
| Relative L1 at L1 optimum (%) | 16.79827 |
| Relative L1 at chi-square optimum (%) | 16.92594 |
| Published chi-square | 0.70955 |
| Chi-square at L1 optimum | 0.62418 |
| Chi-square at chi-square optimum | 0.59038 |
| L1 optimum distance from published point | 0.00215 |
| Chi-square optimum distance from published point | 0.01453 |
| Distance between deterministic optima | 0.01377 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.10111 |
| Minimum bulk ESS | 42.01626 |
| Minimum tail ESS | 86.18935 |
| Mean acceptance rate | 0.2752 |
| Minimum sampled relative L1 (%) | 15.836 |
| Maximum absolute parameter correlation | 0.92211 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 12.14237 | [10.11766, 55.01028] | 1.84859 |
| std | 10.0813 | [4.95053, 220.61491] | 10.69626 |
| p10 | 3.3393 | [1.01531, 5.04548] | 0.60344 |
| p25 | 5.06826 | [2.0163, 6.67541] | 0.45964 |
| p50 | 8.59919 | [5.33806, 9.66013] | 0.25131 |
| p75 | 15.13607 | [12.35191, 25.75505] | 0.44276 |
| p90 | 24.58521 | [16.19437, 100.26982] | 1.70988 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
