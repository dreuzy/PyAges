:orphan:

# OZRKPAS1-28__L166

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| c2__mean_age | [0.01, 75743] | 25248 | 25252 | 25252 | 30642 | [30066, 31239] | 0.01915 |
| fraction_component_1 | [0, 1] | 0.03958 | 0.03997 | 0.03997 | 0.04004 | [0.03882, 0.04117] | 0.02924 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.19436 | 0.01944 | 0.19436 | 0.19241 | 0.19436 | 0.19436 | 1.7137e-14 |
| 14C | 8.09216 | 1.61843 | 8.09216 | 8.09135 | 8.09216 | 8.09216 | -6.5855e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.00999 |
| Relative L1 at L1 optimum (%) | 3.0308e-13 |
| Relative L1 at chi-square optimum (%) | 7.7352e-11 |
| Published chi-square | 0.01 |
| Chi-square at L1 optimum | 3.3704e-28 |
| Chi-square at chi-square optimum | 1.4876e-23 |
| L1 optimum distance from published point | 0.00028499 |
| Chi-square optimum distance from published point | 0.00028499 |
| Distance between deterministic optima | 7.0948e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00603 |
| Minimum bulk ESS | 1741.71479 |
| Minimum tail ESS | 1901.36609 |
| Mean acceptance rate | 0.01563 |
| Minimum sampled relative L1 (%) | 0.09902 |
| Maximum absolute parameter correlation | 0.42374 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 29409 | [28882, 29975] | 0.01858 |
| std | 7352.74172 | [7169.02702, 7542.27362] | 0.02538 |
| p10 | 24441 | [24004, 24911] | 0.01856 |
| p25 | 27192 | [26686, 27716] | 0.01894 |
| p50 | 30116 | [29551, 30699] | 0.01907 |
| p75 | 33214 | [32589, 33859] | 0.01913 |
| p90 | 36224 | [35543, 36929] | 0.01912 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
