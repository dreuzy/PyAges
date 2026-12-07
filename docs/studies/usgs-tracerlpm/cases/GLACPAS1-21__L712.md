:orphan:

# GLACPAS1-21__L712

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| model_parameter_1 | [1e-06, 10] | 0.33135 | 0.33123 | 0.33123 | 0.33911 | [0.2624, 0.44329] | 0.2667 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 50.1 | 5.01 | 50.1 | 50.10167 | 50.1 | 50.1 | 9.9277e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00334 |
| Relative L1 at L1 optimum (%) | 9.9277e-14 |
| Relative L1 at chi-square optimum (%) | 2.8365e-14 |
| Published chi-square | 1.116e-07 |
| Chi-square at L1 optimum | 9.856e-29 |
| Chi-square at chi-square optimum | 8.0457e-30 |
| L1 optimum distance from published point | 1.1304e-05 |
| Chi-square optimum distance from published point | 1.1304e-05 |
| Distance between deterministic optima | 4.2855e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00686 |
| Minimum bulk ESS | 1019.13822 |
| Minimum tail ESS | 796.86486 |
| Mean acceptance rate | 0.73463 |
| Minimum sampled relative L1 (%) | 1.8501e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7600 | [7600, 7600] | 2.3934e-16 |
| std | 6258.93988 | [5505.72451, 7156.02452] | 0.13184 |
| p10 | 2296.67599 | [1952.17185, 2645.67456] | 0.15098 |
| p25 | 3478.45615 | [3068.71851, 3866.50907] | 0.11468 |
| p50 | 5722.8512 | [5328.26173, 6055.31185] | 0.06352 |
| p75 | 9592.5117 | [9507.0716, 9608.37362] | 0.00528 |
| p90 | 15191 | [14468, 15952] | 0.04884 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
