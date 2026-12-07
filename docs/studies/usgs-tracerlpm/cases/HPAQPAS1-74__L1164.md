:orphan:

# HPAQPAS1-74__L1164

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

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
| mean_age | [0.01, 100] | 20.41142 | 20.41143 | 19.9793 | 20.07604 | [19.05126, 20.91376] | 0.04639 |
| model_parameter_1 | [1e-06, 10] | 0.02549 | 0.0272 | 0.03211 | 0.03126 | [0.02128, 0.04257] | 0.34058 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.53918 | 0.12696 | 2.53897 | 2.49895 | 2.50998 | 2.53853 | -0.23001 |
| 3He(trit) | 5.87 | 0.49 | 5.87054 | 5.77553 | 5.87 | 5.87128 | -3.3193e-07 |
| 14C | 102.60986 | 10.26099 | 102.42929 | 102.39769 | 102.43267 | 102.17392 | -0.01727 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.40056 |
| Relative L1 at L1 optimum (%) | 1.32272 |
| Relative L1 at chi-square optimum (%) | 0.47249 |
| Published chi-square | 0.13802 |
| Chi-square at L1 optimum | 0.0532 |
| Chi-square at chi-square optimum | 0.00184 |
| L1 optimum distance from published point | 0.00012056 |
| Chi-square optimum distance from published point | 0.00309 |
| Distance between deterministic optima | 0.00308 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted ESS extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 3000 |
| Retained draws represented here | 14406 |
| Maximum R-hat | 1.00382 |
| Minimum bulk ESS | 1744.21635 |
| Minimum tail ESS | 2456.5854 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.49923 |
| Maximum absolute parameter correlation | 0.95741 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20.07604 | [19.05126, 20.91376] | 0.04639 |
| std | 5.01799 | [4.30789, 5.57478] | 0.12623 |
| p10 | 14.18296 | [12.66927, 15.73654] | 0.10813 |
| p25 | 16.46281 | [15.05073, 17.82083] | 0.08413 |
| p50 | 19.46147 | [18.28137, 20.46219] | 0.05603 |
| p75 | 22.98097 | [22.19269, 23.53331] | 0.02917 |
| p90 | 26.61935 | [26.1397, 26.94972] | 0.01521 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
