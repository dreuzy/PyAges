:orphan:

# BISCPAS1-08__L8

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 20.69202 | 20.69157 | 20.74862 | 21.75468 | [21.0091, 22.11442] | 0.0254 |
| model_parameter_1 | [1e-06, 10] | 0.05999 | 0.05962 | 0.06189 | 0.04714 | [0.04181, 0.05626] | 0.15319 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.23824 | 0.12382 | 1.19346 | 1.17712 | 1.17618 | 1.18212 | -0.50121 |
| 3He(trit) | 3.295 | 0.659 | 3.37946 | 3.30755 | 3.295 | 3.39976 | -1.3266e-07 |
| SF6 | 3.48477 | 0.69695 | 3.69209 | 3.75625 | 3.75557 | 3.74896 | 0.38855 |
| 14C | 72.84237 | 14.56847 | 72.41261 | 72.25312 | 72.24954 | 72.30217 | -0.04069 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 13.91648 |
| Relative L1 at L1 optimum (%) | 13.59693 |
| Relative L1 at chi-square optimum (%) | 16.03438 |
| Published chi-square | 0.3974 |
| Chi-square at L1 optimum | 0.40384 |
| Chi-square at chi-square optimum | 0.37575 |
| L1 optimum distance from published point | 2.6049e-05 |
| Chi-square optimum distance from published point | 0.00042212 |
| Distance between deterministic optima | 0.00043402 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01381 |
| Minimum bulk ESS | 560.92354 |
| Minimum tail ESS | 131.64481 |
| Mean acceptance rate | 0.59623 |
| Minimum sampled relative L1 (%) | 8.2644 |
| Maximum absolute parameter correlation | 0.93799 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21.75468 | [21.0091, 22.11442] | 0.0254 |
| std | 6.67756 | [6.36999, 7.08124] | 0.05326 |
| p10 | 14.14331 | [13.10845, 14.73369] | 0.05746 |
| p25 | 16.95905 | [15.95079, 17.49872] | 0.04564 |
| p50 | 20.79216 | [19.90156, 21.21928] | 0.03169 |
| p75 | 25.46665 | [24.85806, 25.79817] | 0.01846 |
| p90 | 30.54565 | [30.17344, 30.8468] | 0.01102 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
