:orphan:

# GLACPAS1-34__L662

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 25.47127 | 25.93057 | 25.6539 | 29.42231 | [24.89035, 40.68655] | 0.26844 |
| model_parameter_1 | [1e-06, 10] | 0.53581 | 0.53581 | 0.53002 | 0.75707 | [0.45368, 1.22557] | 0.50979 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 8.72727 | 0.87273 | 7.86718 | 7.77192 | 7.7687 | 7.77016 | -1.09837 |
| 3He(trit) | 47.01722 | 9.40344 | 46.66277 | 46.17082 | 47.01722 | 46.64748 | -3.424e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 12.74694 |
| Relative L1 at L1 optimum (%) | 10.98366 |
| Relative L1 at chi-square optimum (%) | 11.75335 |
| Published chi-square | 1.20642 |
| Chi-square at L1 optimum | 1.20641 |
| Chi-square at chi-square optimum | 1.20429 |
| L1 optimum distance from published point | 0.00325 |
| Chi-square optimum distance from published point | 0.00135 |
| Distance between deterministic optima | 0.002 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01573 |
| Minimum bulk ESS | 433.91854 |
| Minimum tail ESS | 508.69745 |
| Mean acceptance rate | 0.38387 |
| Minimum sampled relative L1 (%) | 11.04541 |
| Maximum absolute parameter correlation | 0.95297 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 29.42231 | [24.89035, 40.68655] | 0.26844 |
| std | 36.06858 | [23.77121, 63.64274] | 0.55272 |
| p10 | 5.3219 | [4.90592, 6.41718] | 0.14198 |
| p25 | 9.05934 | [8.51576, 10.22739] | 0.09447 |
| p50 | 17.52512 | [16.75203, 19.16356] | 0.0688 |
| p75 | 35.19218 | [31.08567, 44.35353] | 0.18851 |
| p90 | 67.0297 | [52.50782, 97.43162] | 0.3351 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
