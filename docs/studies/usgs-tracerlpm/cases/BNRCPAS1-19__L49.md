:orphan:

# BNRCPAS1-19__L49

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 142.09728] | 47.36576 | 47.38044 | 47.38042 | 47.3759 | [47.31033, 47.4447] | 0.00142 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.83699 | 0.03837 | 3.837 | 3.85133 | 3.83699 | 3.83702 | 4.1342e-08 |
| 3He(trit) | 28.51 | 4.2765 | 28.382 | 28.51016 | 28.41994 | 28.42011 | -0.02106 |
| 14C | 64.28719 | 3.21436 | 64.45612 | 64.50321 | 64.49453 | 64.49455 | 0.0645 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.71038 |
| Relative L1 at L1 optimum (%) | 0.63841 |
| Relative L1 at chi-square optimum (%) | 0.63854 |
| Published chi-square | 0.14425 |
| Chi-square at L1 optimum | 0.0046 |
| Chi-square at chi-square optimum | 0.0046 |
| L1 optimum distance from published point | 0.00010334 |
| Chi-square optimum distance from published point | 0.00010314 |
| Distance between deterministic optima | 1.9945e-07 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0032 |
| Minimum bulk ESS | 2883.8474 |
| Minimum tail ESS | 2871.20223 |
| Mean acceptance rate | 0.2564 |
| Minimum sampled relative L1 (%) | 0.63848 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 47.3759 | [47.31033, 47.4447] | 0.00142 |
| std | 6.69996 | [6.69069, 6.70969] | 0.00142 |
| p10 | 39.16133 | [39.10714, 39.21821] | 0.00142 |
| p25 | 42.65228 | [42.59325, 42.71422] | 0.00142 |
| p50 | 46.90759 | [46.84267, 46.97571] | 0.00142 |
| p75 | 51.58896 | [51.51756, 51.66389] | 0.00142 |
| p90 | 56.19206 | [56.11429, 56.27367] | 0.00142 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
