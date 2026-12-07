:orphan:

# FLORPAS1-02__L85

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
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
| mean_age | [0.01, 100] | 14.14549 | 14.05638 | 14.11223 | 24.22703 | [13.53856, 50.43145] | 0.7614 |
| model_parameter_1 | [1e-06, 10] | 0.37572 | 0.40061 | 0.39443 | 4.39995 | [0.3518, 9.41739] | 1.03019 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.46395 | 0.24639 | 2.45806 | 2.44243 | 2.46395 | 2.45792 | -6.4268e-06 |
| 3He(trit) | 5.71 | 1.142 | 5.72162 | 5.65011 | 5.71 | 5.72167 | -3.765e-09 |
| 14C | 57.41945 | 11.48389 | 53.67632 | 53.58474 | 53.53051 | 53.55444 | -0.33864 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 8.60075 |
| Relative L1 at L1 optimum (%) | 6.77292 |
| Relative L1 at chi-square optimum (%) | 7.18021 |
| Published chi-square | 0.12188 |
| Chi-square at L1 optimum | 0.11468 |
| Chi-square at chi-square optimum | 0.11397 |
| L1 optimum distance from published point | 0.00187 |
| Chi-square optimum distance from published point | 0.00134 |
| Distance between deterministic optima | 0.00058939 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.17012 |
| Minimum bulk ESS | 26.40201 |
| Minimum tail ESS | 18.71986 |
| Mean acceptance rate | 0.57037 |
| Minimum sampled relative L1 (%) | 7.78252 |
| Maximum absolute parameter correlation | 0.98056 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 24.22703 | [13.53856, 50.43145] | 0.7614 |
| std | 72.7374 | [11.85151, 218.88446] | 1.42315 |
| p10 | 1.14793 | [0.9183, 4.30531] | 1.47527 |
| p25 | 2.27881 | [1.82332, 6.54785] | 1.03662 |
| p50 | 6.11557 | [4.91351, 10.85104] | 0.48544 |
| p75 | 18.24289 | [16.4117, 20.20435] | 0.10395 |
| p90 | 52.84669 | [28.89283, 84.37738] | 0.52496 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
