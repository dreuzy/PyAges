:orphan:

# BISCPAS1-09__L9

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.48961 | 7.96502 | 8.55106 | 8.19282 | [7.78999, 9.04797] | 0.07677 |
| model_parameter_1 | [1e-06, 10] | 0.76688 | 1.00157 | 0.76883 | 0.89908 | [0.60927, 1.11922] | 0.28359 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.96865 | 0.19687 | 1.90492 | 1.90149 | 1.96865 | 1.89969 | 2.4584e-10 |
| 3He(trit) | 2.16 | 0.432 | 2.18855 | 2.16166 | 2.16 | 2.19087 | 8.6453e-12 |
| SF6 | 5.88191 | 1.17638 | 6.74476 | 6.82577 | 7.00195 | 6.81367 | 0.9521 |
| 14C | 65.8828 | 13.17656 | 66.8201 | 66.69284 | 66.41129 | 66.71602 | 0.04011 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 20.76469 |
| Relative L1 at L1 optimum (%) | 19.84417 |
| Relative L1 at chi-square optimum (%) | 22.03811 |
| Published chi-square | 0.76394 |
| Chi-square at L1 optimum | 0.9081 |
| Chi-square at chi-square optimum | 0.75917 |
| L1 optimum distance from published point | 0.017 |
| Chi-square optimum distance from published point | 0.00045592 |
| Distance between deterministic optima | 0.01697 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01551 |
| Minimum bulk ESS | 636.27456 |
| Minimum tail ESS | 673.86724 |
| Mean acceptance rate | 0.1399 |
| Minimum sampled relative L1 (%) | 19.90099 |
| Maximum absolute parameter correlation | 0.44134 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.19282 | [7.78999, 9.04797] | 0.07677 |
| std | 10.96932 | [9.94692, 11.76445] | 0.08285 |
| p10 | 1.27561 | [1.02682, 1.87973] | 0.33431 |
| p25 | 2.19599 | [1.8105, 3.08408] | 0.28998 |
| p50 | 4.41376 | [3.79532, 5.73656] | 0.21991 |
| p75 | 9.51371 | [8.70044, 11.08236] | 0.12518 |
| p90 | 19.1114 | [18.51327, 20.05425] | 0.04032 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
