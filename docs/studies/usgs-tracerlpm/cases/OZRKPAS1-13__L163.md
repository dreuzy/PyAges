:orphan:

# OZRKPAS1-13__L163

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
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
| c1__mean_age | [0.01, 100] | 2.72828 | 3.00369 | 9.84703 | 13.53419 | [9.738, 15.67864] | 0.21947 |
| fraction_component_1 | [0, 1] | 0.04979 | 0.05332 | 0.08281 | 0.09467 | [0.08052, 0.10505] | 0.12955 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.29154 | 0.02915 | 0.2771 | 0.27955 | 0.29154 | 0.30732 | -6.6538e-07 |
| SF6 | 0.76488 | 0.15298 | 0.40217 | 0.40669 | 0.43121 | 0.50908 | -2.18122 |
| 14C | 76.14433 | 15.22887 | 64.674 | 64.66035 | 64.79664 | 66.21716 | -0.74514 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 66.02345 |
| Relative L1 at L1 optimum (%) | 58.52724 |
| Relative L1 at chi-square optimum (%) | 51.89508 |
| Published chi-square | 6.22021 |
| Chi-square at L1 optimum | 5.31295 |
| Chi-square at chi-square optimum | 3.5142 |
| L1 optimum distance from published point | 0.00317 |
| Chi-square optimum distance from published point | 0.05549 |
| Distance between deterministic optima | 0.0527 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00507 |
| Minimum bulk ESS | 1788.31744 |
| Minimum tail ESS | 1880.65412 |
| Mean acceptance rate | 0.39807 |
| Minimum sampled relative L1 (%) | 49.26341 |
| Maximum absolute parameter correlation | 0.85234 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3713.09427 | [3670.89242, 3770.68226] | 0.01344 |
| std | 1317.61753 | [1244.01102, 1367.33784] | 0.0468 |
| p10 | 2851.17401 | [19.07238, 3052.01467] | 0.53188 |
| p25 | 3551.78728 | [3532.63662, 3576.34276] | 0.00615 |
| p50 | 3984.89707 | [3975.79829, 3996.98127] | 0.00266 |
| p75 | 4414.44462 | [4408.5064, 4422.39419] | 0.00157 |
| p90 | 4823.84227 | [4819.25739, 4829.99595] | 0.00111 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
