:orphan:

# BISCPAS1-37__L37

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
| mean_age | [0.01, 100] | 5.46406 | 5.47538 | 5.47962 | 5.43255 | [4.8853, 5.9092] | 0.09424 |
| model_parameter_1 | [1e-06, 10] | 0.8028 | 0.8127 | 0.81103 | 0.83072 | [0.65814, 1.13451] | 0.28672 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.05329 | 0.20533 | 2.05286 | 2.05242 | 2.05329 | 2.05277 | -1.0895e-09 |
| 3He(trit) | 1.02 | 0.204 | 1.02009 | 1.00868 | 1.02 | 1.02011 | -3.7899e-11 |
| 14C | 96.52611 | 19.30522 | 95.73452 | 95.54487 | 95.55233 | 95.55491 | -0.05044 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.16819 |
| Relative L1 at L1 optimum (%) | 1.00882 |
| Relative L1 at chi-square optimum (%) | 1.0423 |
| Published chi-square | 0.00568 |
| Chi-square at L1 optimum | 0.00254 |
| Chi-square at chi-square optimum | 0.00254 |
| L1 optimum distance from published point | 0.00070476 |
| Chi-square optimum distance from published point | 0.00059197 |
| Distance between deterministic optima | 0.00012226 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01822 |
| Minimum bulk ESS | 351.83219 |
| Minimum tail ESS | 456.70712 |
| Mean acceptance rate | 0.20817 |
| Minimum sampled relative L1 (%) | 1.06413 |
| Maximum absolute parameter correlation | 0.66745 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5.43255 | [4.8853, 5.9092] | 0.09424 |
| std | 7.0116 | [6.7209, 7.42055] | 0.04989 |
| p10 | 0.89814 | [0.63658, 1.15698] | 0.28971 |
| p25 | 1.53207 | [1.12437, 1.91926] | 0.25942 |
| p50 | 3.03564 | [2.36579, 3.61903] | 0.20642 |
| p75 | 6.40915 | [5.45225, 7.18135] | 0.13489 |
| p90 | 12.53565 | [11.63681, 13.22048] | 0.06317 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
