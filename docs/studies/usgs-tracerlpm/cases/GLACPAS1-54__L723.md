:orphan:

# GLACPAS1-54__L723

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 187.9879] | 62.66263 | 61.93453 | 61.93453 | 62.08468 | [60.19775, 64.36364] | 0.03355 |
| model_parameter_1 | [1e-06, 10] | 0.24219 | 0.23014 | 0.23014 | 0.23168 | [0.21489, 0.25151] | 0.07903 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 9.43887 | 0.94389 | 9.43888 | 9.29082 | 9.43887 | 9.43887 | -3.7235e-09 |
| SF6 | 0.7047 | 0.14094 | 0.7047 | 0.72007 | 0.7047 | 0.7047 | -6.4446e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.7494 |
| Relative L1 at L1 optimum (%) | 1.3262e-06 |
| Relative L1 at chi-square optimum (%) | 8.4017e-11 |
| Published chi-square | 0.03649 |
| Chi-square at L1 optimum | 4.1672e-15 |
| Chi-square at chi-square optimum | 1.4469e-23 |
| L1 optimum distance from published point | 0.00287 |
| Chi-square optimum distance from published point | 0.00287 |
| Distance between deterministic optima | 8.6502e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01255 |
| Minimum bulk ESS | 862.32258 |
| Minimum tail ESS | 475.59617 |
| Mean acceptance rate | 0.1407 |
| Minimum sampled relative L1 (%) | 0.09557 |
| Maximum absolute parameter correlation | 0.9686 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 62.08468 | [60.19775, 64.36364] | 0.03355 |
| std | 42.26184 | [39.58131, 45.6409] | 0.07169 |
| p10 | 23.04792 | [22.67665, 23.40899] | 0.01589 |
| p25 | 33.09891 | [32.70817, 33.55139] | 0.01274 |
| p50 | 50.67648 | [49.67026, 51.83789] | 0.02139 |
| p75 | 78.32146 | [75.86985, 81.31062] | 0.03473 |
| p90 | 115.36526 | [110.3529, 121.64805] | 0.04895 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
