:orphan:

# GLACPAS1-52__L686

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EPM-DM |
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
| c2__mean_age | [0.01, 26136] | 8712.04629 | 9617.0891 | 9617.08788 | 11088 | [7882.00887, 17639] | 0.43999 |
| fraction_component_1 | [0, 1] | 0.69538 | 0.70869 | 0.70869 | 0.71174 | [0.69387, 0.73633] | 0.02983 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 8.62696 | 0.8627 | 8.62695 | 8.46501 | 8.62696 | 8.62696 | 2.0306e-07 |
| 14C | 97 | 9.7 | 97 | 96.90045 | 97 | 97 | 1.0768e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.97989 |
| Relative L1 at L1 optimum (%) | 2.0306e-06 |
| Relative L1 at chi-square optimum (%) | 2.6616e-12 |
| Published chi-square | 0.03535 |
| Chi-square at L1 optimum | 4.1232e-14 |
| Chi-square at chi-square optimum | 5.7159e-26 |
| L1 optimum distance from published point | 0.02623 |
| Chi-square optimum distance from published point | 0.02623 |
| Distance between deterministic optima | 3.4664e-08 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01106 |
| Minimum bulk ESS | 2352.21096 |
| Minimum tail ESS | 3244.22414 |
| Mean acceptance rate | 0.0152 |
| Minimum sampled relative L1 (%) | 0.11812 |
| Maximum absolute parameter correlation | 0.50043 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3187.62737 | [2368.56447, 4789.5516] | 0.37975 |
| std | 5056.56954 | [3636.39297, 7910.85498] | 0.42266 |
| p10 | 23.0281 | [22.91922, 23.11249] | 0.0042 |
| p25 | 28.65421 | [28.29583, 28.93507] | 0.01115 |
| p50 | 44.24705 | [42.72902, 45.50201] | 0.03134 |
| p75 | 8927.78917 | [6076.46802, 13452] | 0.41304 |
| p90 | 11600 | [8265.80053, 18289] | 0.43204 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
