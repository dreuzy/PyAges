:orphan:

# BISCPAS1-39__L39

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
| mean_age | [0.01, 100] | 7.56565 | 7.44597 | 7.67767 | 7.51331 | [7.26028, 7.86425] | 0.04019 |
| model_parameter_1 | [1e-06, 10] | 0.13115 | 0.08673 | 0.00010396 | 0.09034 | [0.03011, 0.16958] | 0.77193 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.69592 | 0.16959 | 1.74909 | 1.7456 | 1.74598 | 1.68773 | 0.29514 |
| 3He(trit) | 0.88 | 0.176 | 0.89537 | 0.89281 | 0.88 | 0.90959 | -9.4597e-10 |
| 14C | 96.87932 | 19.37586 | 96.96801 | 96.8085 | 96.72383 | 96.84331 | -0.00802 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.45799 |
| Relative L1 at L1 optimum (%) | 3.1119 |
| Relative L1 at chi-square optimum (%) | 3.88346 |
| Published chi-square | 0.09111 |
| Chi-square at L1 optimum | 0.08717 |
| Chi-square at chi-square optimum | 0.03061 |
| L1 optimum distance from published point | 0.00325 |
| Chi-square optimum distance from published point | 0.0093 |
| Distance between deterministic optima | 0.00634 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00532 |
| Minimum bulk ESS | 1477.96971 |
| Minimum tail ESS | 1494.33301 |
| Mean acceptance rate | 0.381 |
| Minimum sampled relative L1 (%) | 3.11922 |
| Maximum absolute parameter correlation | 0.34115 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7.51331 | [7.26028, 7.86425] | 0.04019 |
| std | 3.21468 | [1.85965, 4.36258] | 0.3893 |
| p10 | 4.12507 | [3.21225, 5.39116] | 0.26411 |
| p25 | 5.26873 | [4.41541, 6.24482] | 0.17361 |
| p50 | 6.93919 | [6.35398, 7.41799] | 0.07667 |
| p75 | 9.1119 | [8.54516, 9.51363] | 0.05314 |
| p90 | 11.79434 | [10.00953, 13.12428] | 0.13204 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
