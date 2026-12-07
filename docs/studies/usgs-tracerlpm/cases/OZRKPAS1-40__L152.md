:orphan:

# OZRKPAS1-40__L152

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
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 28.12115 | 28.57122 | 28.57122 | 28.55929 | [28.11861, 28.99125] | 0.01528 |
| c2__mean_age | [0.01, 10692] | 3564.09983 | 3611.79057 | 3611.79057 | 3617.34331 | [3125.56545, 4174.16813] | 0.14494 |
| fraction_component_1 | [0, 1] | 0.28161 | 0.28507 | 0.28507 | 0.28465 | [0.27783, 0.29173] | 0.02441 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.73981 | 0.07398 | 0.73981 | 0.72589 | 0.73981 | 0.73981 | 9.5894e-13 |
| SF6 | 0.59273 | 0.11855 | 0.59273 | 0.60809 | 0.59273 | 0.59273 | 1.8591e-07 |
| 14C | 80.51993 | 16.10399 | 80.51992 | 80.4314 | 80.51993 | 80.51993 | -4.673e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.5833 |
| Relative L1 at L1 optimum (%) | 3.7192e-06 |
| Relative L1 at chi-square optimum (%) | 3.2819e-11 |
| Published chi-square | 0.05224 |
| Chi-square at L1 optimum | 3.4564e-14 |
| Chi-square at chi-square optimum | 1.2719e-24 |
| L1 optimum distance from published point | 0.00417 |
| Chi-square optimum distance from published point | 0.00417 |
| Distance between deterministic optima | 2.359e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01115 |
| Minimum bulk ESS | 1172.41826 |
| Minimum tail ESS | 1181.07778 |
| Mean acceptance rate | 0.07347 |
| Minimum sampled relative L1 (%) | 0.72447 |
| Maximum absolute parameter correlation | 0.57591 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2600.92749 | [2256.24781, 2984.4866] | 0.14 |
| std | 1673.89946 | [1445.52349, 1937.58459] | 0.14698 |
| p10 | 26.79328 | [26.43188, 27.14578] | 0.01332 |
| p25 | 33.33284 | [32.91462, 33.8508] | 0.01404 |
| p50 | 3326.85247 | [2878.79047, 3839.52125] | 0.14439 |
| p75 | 3781.0571 | [3268.53481, 4362.85809] | 0.14471 |
| p90 | 4171.3499 | [3603.39896, 4811.99813] | 0.14487 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
