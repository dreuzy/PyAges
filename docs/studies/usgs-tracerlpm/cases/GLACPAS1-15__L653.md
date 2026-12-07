:orphan:

# GLACPAS1-15__L653

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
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
| mean_age | [0.01, 100] | 22.82715 | 22.71553 | 22.72004 | 22.61649 | [21.58445, 23.67864] | 0.0463 |
| model_parameter_1 | [1e-06, 21.77541] | 4.15508 | 3.95074 | 3.94607 | 3.81723 | [3.18188, 4.81005] | 0.21327 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.64577 | 0.66458 | 6.64577 | 6.59508 | 6.62896 | 6.62997 | -0.0253 |
| 3He(trit) | 20.1569 | 4.03138 | 20.1569 | 19.87681 | 20.1569 | 20.18116 | 6.3398e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.15227 |
| Relative L1 at L1 optimum (%) | 0.25296 |
| Relative L1 at chi-square optimum (%) | 0.35809 |
| Published chi-square | 0.01064 |
| Chi-square at L1 optimum | 0.00063987 |
| Chi-square at chi-square optimum | 0.00060141 |
| L1 optimum distance from published point | 0.00668 |
| Chi-square optimum distance from published point | 0.00683 |
| Distance between deterministic optima | 0.00015494 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01295 |
| Minimum bulk ESS | 601.62064 |
| Minimum tail ESS | 589.33335 |
| Mean acceptance rate | 0.26593 |
| Minimum sampled relative L1 (%) | 0.11451 |
| Maximum absolute parameter correlation | 0.78104 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 22.61649 | [21.58445, 23.67864] | 0.0463 |
| std | 4.68549 | [4.04519, 5.18926] | 0.12209 |
| p10 | 18.42161 | [17.0153, 20.02351] | 0.08165 |
| p25 | 19.27613 | [17.93501, 20.75888] | 0.07325 |
| p50 | 21.17054 | [20.03027, 22.40976] | 0.0562 |
| p75 | 24.41602 | [23.54292, 25.26566] | 0.03528 |
| p90 | 28.68398 | [28.17722, 29.07708] | 0.01569 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
