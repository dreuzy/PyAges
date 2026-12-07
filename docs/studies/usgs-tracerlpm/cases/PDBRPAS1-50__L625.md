:orphan:

# PDBRPAS1-50__L625

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 22.78076 | 22.26958 | 22.44066 | 73.60378 | [54.27377, 89.58578] | 0.23988 |
| model_parameter_1 | [1e-06, 10] | 0.11404 | 0.13726 | 0.13162 | 3.53016 | [2.571, 4.31479] | 0.24698 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.67712 | 0.46771 | 4.66257 | 4.59156 | 4.67712 | 4.66187 | -3.0243e-08 |
| 3He(trit) | 22.46 | 4.492 | 22.546 | 22.14023 | 22.46 | 22.5485 | -7.644e-10 |
| 14C | 119.15308 | 23.83062 | 115.11133 | 114.88757 | 114.3249 | 114.49945 | -0.2026 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.83294 |
| Relative L1 at L1 optimum (%) | 4.05208 |
| Relative L1 at chi-square optimum (%) | 4.62565 |
| Published chi-square | 0.07057 |
| Chi-square at L1 optimum | 0.04105 |
| Chi-square at chi-square optimum | 0.03959 |
| L1 optimum distance from published point | 0.00397 |
| Chi-square optimum distance from published point | 0.00271 |
| Distance between deterministic optima | 0.00127 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 11000 |
| Retained draws represented here | 52806 |
| Maximum R-hat | 1.01267 |
| Minimum bulk ESS | 490.70072 |
| Minimum tail ESS | 119.48027 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 4.31755 |
| Maximum absolute parameter correlation | 0.97231 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 73.60378 | [54.27377, 89.58578] | 0.23988 |
| std | 195.55057 | [123.62494, 262.86332] | 0.35602 |
| p10 | 3.57729 | [3.36417, 3.89855] | 0.07469 |
| p25 | 6.90288 | [6.4806, 7.50887] | 0.07448 |
| p50 | 17.38494 | [16.20404, 18.9036] | 0.07764 |
| p75 | 54.00339 | [45.72685, 59.40691] | 0.12666 |
| p90 | 168.17634 | [129.10073, 196.70056] | 0.20098 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
