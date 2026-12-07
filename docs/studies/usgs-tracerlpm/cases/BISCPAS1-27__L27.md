:orphan:

# BISCPAS1-27__L27

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 7.94256 | 7.94256 | 7.9359 | 7.99063 | [7.61713, 8.44933] | 0.05207 |
| model_parameter_1 | [1e-06, 10] | 0.22433 | 0.22433 | 0.2307 | 0.21645 | [0.12225, 0.27486] | 0.35254 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.75235 | 0.17524 | 1.7518 | 1.74895 | 1.74895 | 1.75175 | -0.01941 |
| 3He(trit) | 1 | 0.2 | 1.00031 | 0.99404 | 0.99404 | 1.00034 | -0.0298 |
| 14C | 93.54161 | 18.70832 | 92.13361 | 91.96808 | 91.96808 | 91.96818 | -0.08411 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.47222 |
| Relative L1 at L1 optimum (%) | 2.47222 |
| Relative L1 at chi-square optimum (%) | 1.7506 |
| Published chi-square | 0.00834 |
| Chi-square at L1 optimum | 0.00834 |
| Chi-square at chi-square optimum | 0.00709 |
| L1 optimum distance from published point | 0 |
| Chi-square optimum distance from published point | 0.00045279 |
| Distance between deterministic optima | 0.00045279 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00927 |
| Minimum bulk ESS | 1285.37895 |
| Minimum tail ESS | 1542.90992 |
| Mean acceptance rate | 0.1125 |
| Minimum sampled relative L1 (%) | 1.81464 |
| Maximum absolute parameter correlation | 0.79054 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7.99063 | [7.61713, 8.44933] | 0.05207 |
| std | 5.25966 | [4.11314, 5.69953] | 0.15081 |
| p10 | 3.06888 | [2.60947, 4.11084] | 0.24461 |
| p25 | 4.37052 | [3.83441, 5.44163] | 0.18387 |
| p50 | 6.60286 | [6.04679, 7.49597] | 0.10974 |
| p75 | 10.03288 | [9.54669, 10.44964] | 0.045 |
| p90 | 14.59016 | [13.73694, 14.91352] | 0.04032 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
