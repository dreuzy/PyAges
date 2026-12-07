:orphan:

# CACBPAS1-29__L986

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | CACBPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 112.92288] | 37.64096 | 37.64096 | 37.65093 | 42.9546 | [38.23542, 60.54922] | 0.25974 |
| model_parameter_1 | [1e-06, 10] | 0.01389 | 0.01391 | 0.01394 | 0.03365 | [0.01637, 0.13108] | 1.70443 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.31975 | 0.0232 | 2.31973 | 2.31736 | 2.31975 | 2.31976 | -5.3804e-05 |
| 3He(trit) | 9.93 | 0.36 | 9.93 | 9.92528 | 9.93281 | 9.93051 | 0.0078 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.15066 |
| Relative L1 at L1 optimum (%) | 0.02835 |
| Relative L1 at chi-square optimum (%) | 0.00542 |
| Published chi-square | 0.01081 |
| Chi-square at L1 optimum | 6.0902e-05 |
| Chi-square at chi-square optimum | 2.0916e-06 |
| L1 optimum distance from published point | 8.9487e-07 |
| Chi-square optimum distance from published point | 6.2487e-05 |
| Distance between deterministic optima | 6.2454e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.32273 |
| Minimum bulk ESS | 15.35631 |
| Minimum tail ESS | 65.45959 |
| Mean acceptance rate | 0.03047 |
| Minimum sampled relative L1 (%) | 0.26676 |
| Maximum absolute parameter correlation | 0.98772 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 42.9546 | [38.23542, 60.54922] | 0.25974 |
| std | 11.17287 | [6.91878, 31.13716] | 1.0838 |
| p10 | 29.92623 | [29.00755, 30.10127] | 0.01827 |
| p25 | 34.9487 | [33.39026, 38.65224] | 0.07528 |
| p50 | 41.51053 | [37.62715, 53.64971] | 0.19299 |
| p75 | 49.46767 | [42.4821, 75.00755] | 0.32875 |
| p90 | 57.75614 | [47.37782, 101.17201] | 0.4657 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
