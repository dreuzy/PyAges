:orphan:

# HPAQPAS1-70__L1162

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 9.30427 | 9.07715 | 9.07874 | 6.80809 | [3.51448, 9.44368] | 0.43545 |
| model_parameter_1 | [1e-06, 10] | 0.05797 | 0.08119 | 0.08168 | 0.25978 | [0.05531, 7.71638] | 14.74524 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.76176 | 0.08809 | 1.76171 | 1.73214 | 1.76115 | 1.76163 | -0.00685 |
| 3He(trit) | 1.25 | 0.47 | 1.251 | 1.2291 | 1.25 | 1.2519 | -4.5337e-08 |
| 14C | 68.19398 | 6.8194 | 68.10942 | 68.06657 | 68.0129 | 68.01515 | -0.02655 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.53989 |
| Relative L1 at L1 optimum (%) | 0.29977 |
| Relative L1 at chi-square optimum (%) | 0.42147 |
| Published chi-square | 0.11536 |
| Chi-square at L1 optimum | 0.00075199 |
| Chi-square at chi-square optimum | 0.00070608 |
| L1 optimum distance from published point | 0.0023 |
| Chi-square optimum distance from published point | 0.00231 |
| Distance between deterministic optima | 3.6091e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.20318 |
| Minimum bulk ESS | 21.97619 |
| Minimum tail ESS | 83.43913 |
| Mean acceptance rate | 0.38163 |
| Minimum sampled relative L1 (%) | 0.46082 |
| Maximum absolute parameter correlation | 0.7554 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6.80809 | [3.51448, 9.44368] | 0.43545 |
| std | 4.90731 | [3.14659, 15.20615] | 1.22873 |
| p10 | 2.3825 | [0.08951, 5.85347] | 1.20964 |
| p25 | 3.47706 | [0.17799, 7.14014] | 1.00116 |
| p50 | 5.43519 | [0.48072, 8.91118] | 0.77554 |
| p75 | 8.60443 | [1.76803, 11.1279] | 0.5439 |
| p90 | 12.08265 | [7.0987, 13.97216] | 0.28444 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
