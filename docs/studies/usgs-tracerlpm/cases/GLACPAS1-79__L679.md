:orphan:

# GLACPAS1-79__L679

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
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
| mean_age | [0.01, 100] | 21.69114 | 22.03905 | 22.03905 | 22.02773 | [21.57137, 22.53934] | 0.02197 |
| model_parameter_1 | [1e-06, 10] | 1.16023 | 1.12538 | 1.12538 | 1.13207 | [0.98776, 1.33895] | 0.15511 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.63323 | 0.46332 | 4.63323 | 4.54619 | 4.63323 | 4.63323 | -2.6882e-08 |
| SF6 | 3.07333 | 0.61467 | 3.07333 | 3.12138 | 3.07333 | 3.07333 | -2.7313e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.44225 |
| Relative L1 at L1 optimum (%) | 2.7428e-07 |
| Relative L1 at chi-square optimum (%) | 1.4646e-10 |
| Published chi-square | 0.04141 |
| Chi-square at L1 optimum | 7.2272e-16 |
| Chi-square at chi-square optimum | 5.3127e-23 |
| L1 optimum distance from published point | 0.00348 |
| Chi-square optimum distance from published point | 0.00348 |
| Distance between deterministic optima | 8.1866e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00719 |
| Minimum bulk ESS | 1621.95198 |
| Minimum tail ESS | 1397.18502 |
| Mean acceptance rate | 0.28933 |
| Minimum sampled relative L1 (%) | 0.10951 |
| Maximum absolute parameter correlation | 0.01284 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 22.02773 | [21.57137, 22.53934] | 0.02197 |
| std | 10.32832 | [9.45553, 11.06618] | 0.07797 |
| p10 | 12.79146 | [12.07763, 13.66072] | 0.06188 |
| p25 | 14.67359 | [14.0579, 15.39827] | 0.04567 |
| p50 | 18.87498 | [18.42101, 19.3575] | 0.02481 |
| p75 | 26.00554 | [25.39042, 26.65283] | 0.02427 |
| p90 | 35.47781 | [34.19307, 36.61109] | 0.03408 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
