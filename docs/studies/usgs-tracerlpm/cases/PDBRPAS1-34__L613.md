:orphan:

# PDBRPAS1-34__L613

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 32.0633 | 32.3564 | 32.45361 | 32.45473 | [32.24605, 32.76019] | 0.00792 |
| model_parameter_1 | [1e-06, 10] | 0.06885 | 0.07291 | 0.0691 | 0.0742 | [0.06685, 0.08474] | 0.12056 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.40752 | 0.54075 | 5.43405 | 5.30141 | 5.36907 | 5.38279 | -0.07112 |
| 3He(trit) | 50.86 | 10.172 | 50.31292 | 49.31994 | 50.86 | 51.0898 | 3.3893e-07 |
| SF6 | 1.67938 | 0.37138 | 1.64967 | 1.68754 | 1.67938 | 1.6464 | -5.5175e-08 |
| 14C | 144.48028 | 28.89606 | 123.77602 | 123.51052 | 123.49814 | 123.7899 | -0.72612 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 19.9902 |
| Relative L1 at L1 optimum (%) | 15.23368 |
| Relative L1 at chi-square optimum (%) | 17.19385 |
| Published chi-square | 0.58855 |
| Chi-square at L1 optimum | 0.53232 |
| Chi-square at chi-square optimum | 0.52319 |
| L1 optimum distance from published point | 0.00209 |
| Chi-square optimum distance from published point | 0.00276 |
| Distance between deterministic optima | 0.00073848 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.02429 |
| Minimum bulk ESS | 289.99562 |
| Minimum tail ESS | 342.07536 |
| Mean acceptance rate | 0.09033 |
| Minimum sampled relative L1 (%) | 15.27527 |
| Maximum absolute parameter correlation | 0.96115 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 32.45473 | [32.24605, 32.76019] | 0.00792 |
| std | 12.48318 | [11.82754, 13.44093] | 0.06462 |
| p10 | 18.72469 | [18.05465, 19.29566] | 0.03314 |
| p25 | 23.42737 | [22.90497, 23.89889] | 0.02121 |
| p50 | 30.21883 | [29.98807, 30.52852] | 0.00894 |
| p75 | 38.98858 | [38.66064, 39.568] | 0.01164 |
| p90 | 48.94379 | [47.99867, 50.40183] | 0.02455 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
