:orphan:

# GLACPAS1-31__L659

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| mean_age | [0.01, 100] | 10.36231 | 10.36345 | 10.37324 | 10.09038 | [8.63894, 10.77292] | 0.10574 |
| model_parameter_1 | [1e-06, 10] | 0.15171 | 0.16492 | 0.15635 | 0.17959 | [0.12973, 0.31612] | 0.51896 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.94044 | 0.69404 | 7.10722 | 7.08743 | 7.12988 | 7.10001 | 0.27295 |
| 3He(trit) | 6.013 | 1.2026 | 5.90315 | 5.85312 | 6.013 | 5.91605 | -2.0657e-08 |
| SF6 | 6.60451 | 1.3209 | 5.57178 | 5.64436 | 5.65111 | 5.64426 | -0.72178 |
| 14C | 104.29801 | 10.4298 | 105.22091 | 105.02537 | 105.04944 | 105.04126 | 0.07205 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 20.01203 |
| Relative L1 at L1 optimum (%) | 17.8855 |
| Relative L1 at chi-square optimum (%) | 19.16352 |
| Published chi-square | 0.59576 |
| Chi-square at L1 optimum | 0.60065 |
| Chi-square at chi-square optimum | 0.59292 |
| L1 optimum distance from published point | 0.00093438 |
| Chi-square optimum distance from published point | 0.00033722 |
| Distance between deterministic optima | 0.00061004 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.03472 |
| Minimum bulk ESS | 139.6239 |
| Minimum tail ESS | 817.24922 |
| Mean acceptance rate | 0.1933 |
| Minimum sampled relative L1 (%) | 17.21675 |
| Maximum absolute parameter correlation | 0.94716 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.09038 | [8.63894, 10.77292] | 0.10574 |
| std | 6.05729 | [5.45331, 6.92865] | 0.12178 |
| p10 | 4.23072 | [2.72035, 5.14481] | 0.28653 |
| p25 | 5.87493 | [4.07916, 6.8577] | 0.23647 |
| p50 | 8.59051 | [6.61122, 9.51836] | 0.16921 |
| p75 | 12.63441 | [10.91228, 13.3657] | 0.09709 |
| p90 | 17.75901 | [16.90161, 18.17881] | 0.03596 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
