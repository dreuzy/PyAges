:orphan:

# NACPPASGA-30__L419

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | NACPPASG |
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
| c2__mean_age | [0.01, 348.91242] | 116.30414 | 115.75586 | 115.73233 | 199.85807 | [112.07121, 305.78276] | 0.48462 |
| fraction_component_1 | [0, 1] | 0.04126 | 0.0411 | 0.0411 | 0.04322 | [0.04008, 0.04454] | 0.05157 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.19 | 0.0095 | 0.18894 | 0.19043 | 0.19 | 0.19 | 7.8884e-14 |
| 14C | 100 | 4.15 | 98.0831 | 98.07637 | 98.07649 | 98.07649 | -0.4635 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.14754 |
| Relative L1 at L1 optimum (%) | 1.92351 |
| Relative L1 at chi-square optimum (%) | 1.92395 |
| Published chi-square | 0.21686 |
| Chi-square at L1 optimum | 0.21483 |
| Chi-square at chi-square optimum | 0.21483 |
| L1 optimum distance from published point | 0.00112 |
| Chi-square optimum distance from published point | 0.00116 |
| Distance between deterministic optima | 4.7708e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0053 |
| Minimum bulk ESS | 1024.15517 |
| Minimum tail ESS | 641.24592 |
| Mean acceptance rate | 0.14643 |
| Minimum sampled relative L1 (%) | 1.82418 |
| Maximum absolute parameter correlation | 0.47773 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 190.96793 | [107.65787, 292.35014] | 0.48357 |
| std | 48.59905 | [26.39068, 74.75893] | 0.49763 |
| p10 | 158.53153 | [89.33183, 242.71928] | 0.48378 |
| p25 | 176.94763 | [99.38217, 270.94062] | 0.48477 |
| p50 | 196.19572 | [110.10564, 300.29916] | 0.4847 |
| p75 | 216.48079 | [121.45077, 331.29269] | 0.48467 |
| p90 | 236.14812 | [132.46652, 361.3673] | 0.48466 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
