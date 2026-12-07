:orphan:

# PDBRPAS1-26__L608

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 6.41432 | 6.31061 | 6.55693 | 6.27729 | [6.0943, 6.46502] | 0.02953 |
| model_parameter_1 | [1e-06, 10] | 0.12168 | 0.15435 | 0.10047 | 0.13969 | [0.05161, 0.24658] | 0.69786 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.45455 | 0.54545 | 5.39219 | 5.3771 | 5.41256 | 5.33114 | -0.07698 |
| 3He(trit) | 2.22 | 0.444 | 2.25455 | 2.25029 | 2.22 | 2.29405 | -2.3191e-09 |
| SF6 | 6.52299 | 0.2998 | 6.55987 | 6.64158 | 6.67657 | 6.59823 | 0.51228 |
| 14C | 103.03892 | 20.60778 | 102.51028 | 102.31791 | 102.25919 | 102.40429 | -0.03784 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.30189 |
| Relative L1 at L1 optimum (%) | 3.88093 |
| Relative L1 at chi-square optimum (%) | 7.36721 |
| Published chi-square | 0.18251 |
| Chi-square at L1 optimum | 0.26979 |
| Chi-square at chi-square optimum | 0.14293 |
| L1 optimum distance from published point | 0.00242 |
| Chi-square optimum distance from published point | 0.00181 |
| Distance between deterministic optima | 0.00419 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00517 |
| Minimum bulk ESS | 1441.87688 |
| Minimum tail ESS | 1790.73645 |
| Mean acceptance rate | 0.36067 |
| Minimum sampled relative L1 (%) | 3.72734 |
| Maximum absolute parameter correlation | 0.28832 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6.27729 | [6.0943, 6.46502] | 0.02953 |
| std | 3.35642 | [2.0014, 4.36855] | 0.35263 |
| p10 | 2.94554 | [2.23802, 4.01128] | 0.30101 |
| p25 | 3.95904 | [3.23791, 4.84889] | 0.20346 |
| p50 | 5.55522 | [5.00338, 6.01133] | 0.09072 |
| p75 | 7.76232 | [7.31269, 8.02034] | 0.04558 |
| p90 | 10.69116 | [8.89864, 11.6864] | 0.13038 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
