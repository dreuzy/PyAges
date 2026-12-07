:orphan:

# BISCPAS1-06__L6

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 23.95069 | 24.85672 | 24.43467 | 62.92568 | [48.86669, 82.08848] | 0.26398 |
| model_parameter_1 | [1e-06, 10] | 0.14364 | 0.14364 | 0.15232 | 0.82266 | [0.38159, 3.7133] | 2.02497 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.47022 | 0.14702 | 1.47022 | 1.4449 | 1.47022 | 1.47022 | -1.1785e-07 |
| 14C | 74.26087 | 14.85217 | 74.26087 | 74.10616 | 74.51937 | 74.26087 | 0.0174 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.93064 |
| Relative L1 at L1 optimum (%) | 0.3481 |
| Relative L1 at chi-square optimum (%) | 3.5372e-11 |
| Published chi-square | 0.02977 |
| Chi-square at L1 optimum | 0.00030293 |
| Chi-square at chi-square optimum | 2.6511e-24 |
| L1 optimum distance from published point | 0.00641 |
| Chi-square optimum distance from published point | 0.00348 |
| Distance between deterministic optima | 0.00305 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01096 |
| Minimum bulk ESS | 519.1835 |
| Minimum tail ESS | 561.9031 |
| Mean acceptance rate | 0.4519 |
| Minimum sampled relative L1 (%) | 0.62862 |
| Maximum absolute parameter correlation | 0.50139 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 62.92568 | [48.86669, 82.08848] | 0.26398 |
| std | 72.28523 | [57.51269, 210.04009] | 1.05504 |
| p10 | 8.4378 | [3.52468, 19.86951] | 0.96855 |
| p25 | 14.0986 | [6.8009, 30.69464] | 0.84738 |
| p50 | 27.79488 | [16.93319, 52.53028] | 0.64035 |
| p75 | 61.62188 | [50.39078, 91.74133] | 0.33552 |
| p90 | 140.5083 | [112.96407, 176.04012] | 0.22446 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
