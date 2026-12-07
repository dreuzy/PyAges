:orphan:

# GLACPAS1-72__L727

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 450.86203] | 150.28734 | 150.28735 | 147.96698 | 148.14409 | [143.33103, 154.44435] | 0.03751 |
| model_parameter_1 | [1e-06, 10] | 0.06138 | 0.06355 | 0.06646 | 0.06602 | [0.05741, 0.07445] | 0.12904 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.21 | 0.321 | 3.20459 | 3.16473 | 3.16409 | 3.20409 | -0.14302 |
| SF6 | 0.55858 | 0.11172 | 0.55897 | 0.56835 | 0.55858 | 0.55898 | 6.032e-08 |
| 14C | 104 | 10.4 | 105.63828 | 105.62987 | 105.64835 | 105.7871 | 0.1585 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.72786 |
| Relative L1 at L1 optimum (%) | 3.01513 |
| Relative L1 at chi-square optimum (%) | 1.97545 |
| Published chi-square | 0.05211 |
| Chi-square at L1 optimum | 0.04557 |
| Chi-square at chi-square optimum | 0.02988 |
| L1 optimum distance from published point | 0.00015347 |
| Chi-square optimum distance from published point | 0.00366 |
| Distance between deterministic optima | 0.00365 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00525 |
| Minimum bulk ESS | 1805.97355 |
| Minimum tail ESS | 2006.78152 |
| Mean acceptance rate | 0.00373 |
| Minimum sampled relative L1 (%) | 1.82732 |
| Maximum absolute parameter correlation | 0.88128 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 148.14409 | [143.33103, 154.44435] | 0.03751 |
| std | 138.99326 | [133.52888, 145.97084] | 0.04476 |
| p10 | 23.84506 | [23.41819, 24.29339] | 0.01835 |
| p25 | 49.19096 | [48.10744, 50.56563] | 0.02499 |
| p50 | 105.52108 | [102.32416, 109.64884] | 0.03471 |
| p75 | 201.8667 | [194.91307, 210.84745] | 0.03947 |
| p90 | 329.33107 | [317.28033, 344.57405] | 0.04144 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
