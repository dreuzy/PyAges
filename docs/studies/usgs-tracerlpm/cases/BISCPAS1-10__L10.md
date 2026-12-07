:orphan:

# BISCPAS1-10__L10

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
| mean_age | [0.01, 100] | 8.84787 | 8.84821 | 8.8407 | 8.80575 | [8.2751, 9.20777] | 0.05296 |
| model_parameter_1 | [1e-06, 10] | 0.28009 | 0.28475 | 0.28539 | 0.28911 | [0.24846, 0.35095] | 0.17725 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.71787 | 0.17179 | 1.71964 | 1.7157 | 1.7178 | 1.7185 | -0.0003759 |
| 3He(trit) | 1.285 | 0.257 | 1.28844 | 1.27338 | 1.285 | 1.28466 | -2.2828e-09 |
| 14C | 80.99901 | 16.1998 | 82.34198 | 82.16681 | 82.17009 | 82.16635 | 0.07229 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.47208 |
| Relative L1 at L1 optimum (%) | 1.44956 |
| Relative L1 at chi-square optimum (%) | 1.50418 |
| Published chi-square | 0.0074 |
| Chi-square at L1 optimum | 0.00523 |
| Chi-square at chi-square optimum | 0.00521 |
| L1 optimum distance from published point | 0.0003291 |
| Chi-square optimum distance from published point | 0.00037816 |
| Distance between deterministic optima | 7.0028e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00941 |
| Minimum bulk ESS | 1245.03184 |
| Minimum tail ESS | 1309.21373 |
| Mean acceptance rate | 0.18413 |
| Minimum sampled relative L1 (%) | 1.49855 |
| Maximum absolute parameter correlation | 0.93725 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.80575 | [8.2751, 9.20777] | 0.05296 |
| std | 6.69678 | [6.44721, 6.98108] | 0.03986 |
| p10 | 2.91598 | [2.45356, 3.28698] | 0.14291 |
| p25 | 4.31495 | [3.73252, 4.76877] | 0.12008 |
| p50 | 6.87963 | [6.18381, 7.40371] | 0.08866 |
| p75 | 11.13258 | [10.44415, 11.63338] | 0.05341 |
| p90 | 17.05965 | [16.55516, 17.42985] | 0.02564 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
