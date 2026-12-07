:orphan:

# GLACPAS1-33__L661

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
| mean_age | [0.01, 100] | 15.89398 | 15.86119 | 15.86119 | 73.92373 | [56.27539, 84.58558] | 0.19148 |
| model_parameter_1 | [1e-06, 10] | 0.33377 | 0.35559 | 0.35559 | 8.72837 | [6.70098, 9.7229] | 0.17311 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 8.9906 | 0.89906 | 8.99059 | 8.91812 | 8.9906 | 8.9906 | 1.5745e-09 |
| 3He(trit) | 25.81614 | 5.16323 | 25.81614 | 25.47295 | 25.81614 | 25.81614 | 6.521e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.13548 |
| Relative L1 at L1 optimum (%) | 1.32e-06 |
| Relative L1 at chi-square optimum (%) | 2.2848e-07 |
| Published chi-square | 0.01092 |
| Chi-square at L1 optimum | 4.2549e-15 |
| Chi-square at chi-square optimum | 4.4851e-16 |
| L1 optimum distance from published point | 0.00156 |
| Chi-square optimum distance from published point | 0.00156 |
| Distance between deterministic optima | 7.0735e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00672 |
| Minimum bulk ESS | 1827.97837 |
| Minimum tail ESS | 1633.38058 |
| Mean acceptance rate | 0.61003 |
| Minimum sampled relative L1 (%) | 1.47817 |
| Maximum absolute parameter correlation | 0.93243 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 73.92373 | [56.27539, 84.58558] | 0.19148 |
| std | 310.16587 | [208.54596, 370.92893] | 0.26177 |
| p10 | 1.51163 | [1.42924, 1.6579] | 0.07563 |
| p25 | 3.00991 | [2.83928, 3.30383] | 0.07717 |
| p50 | 8.18661 | [7.63856, 8.98722] | 0.08237 |
| p75 | 30.54774 | [27.60481, 33.54789] | 0.09728 |
| p90 | 127.42773 | [107.73058, 141.07526] | 0.13084 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
