:orphan:

# PDBRPAS1-47__L622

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
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 22.71799 | 26.18145 | 22.6959 | 26.17406 | [25.78568, 26.53115] | 0.01424 |
| model_parameter_1 | [1e-06, 10] | 0.05299 | 0.01453 | 0.0555 | 0.01561 | [0.01203, 0.02054] | 0.27245 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.63323 | 0.46332 | 4.10584 | 4.04439 | 3.67739 | 4.07144 | -2.06301 |
| 3He(trit) | 13.32 | 2.664 | 14.45674 | 14.15808 | 13.32 | 14.5118 | -1.4639e-08 |
| SF6 | 2.17465 | 0.91477 | 2.91469 | 2.96533 | 2.17465 | 2.97747 | 5.4586e-07 |
| 14C | 128.24777 | 25.64955 | 114.79083 | 114.55118 | 116.91398 | 114.57468 | -0.44187 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 66.03993 |
| Relative L1 at L1 optimum (%) | 29.46749 |
| Relative L1 at chi-square optimum (%) | 68.65138 |
| Published chi-square | 2.74642 |
| Chi-square at L1 optimum | 4.45124 |
| Chi-square at chi-square optimum | 2.72473 |
| L1 optimum distance from published point | 0.02464 |
| Chi-square optimum distance from published point | 0.00023634 |
| Distance between deterministic optima | 0.02482 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.11572 |
| Minimum bulk ESS | 35.86198 |
| Minimum tail ESS | 14.47327 |
| Mean acceptance rate | 0.5912 |
| Minimum sampled relative L1 (%) | 29.54967 |
| Maximum absolute parameter correlation | 0.95175 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 26.17406 | [25.78568, 26.53115] | 0.01424 |
| std | 4.6277 | [4.07449, 5.24041] | 0.12597 |
| p10 | 20.57255 | [19.61078, 21.35378] | 0.04236 |
| p25 | 22.88532 | [22.12623, 23.47095] | 0.02938 |
| p50 | 25.76918 | [25.24189, 26.14023] | 0.01743 |
| p75 | 28.96325 | [28.64607, 29.37594] | 0.0126 |
| p90 | 32.21085 | [31.58452, 32.93894] | 0.02102 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
