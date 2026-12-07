:orphan:

# HPAQPAS1-22__L1151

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
| mean_age | [0.01, 100] | 25.35043 | 25.25083 | 25.12449 | 24.86121 | [24.03063, 25.45686] | 0.02868 |
| model_parameter_1 | [1e-06, 10] | 0.00114 | 1e-06 | 0.00336 | 0.00427 | [0.0009181, 0.00982] | 1.04321 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.5047 | 0.17524 | 3.50475 | 3.44841 | 3.5047 | 3.50521 | 7.0134e-08 |
| 3He(trit) | 11.11 | 0.76 | 11.10706 | 10.92968 | 11.00317 | 11.10787 | -0.14056 |
| 14C | 106.83368 | 10.68337 | 107.28253 | 107.23652 | 106.98656 | 107.17031 | 0.01431 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.60641 |
| Relative L1 at L1 optimum (%) | 1.10466 |
| Relative L1 at chi-square optimum (%) | 0.34874 |
| Published chi-square | 0.16092 |
| Chi-square at L1 optimum | 0.01996 |
| Chi-square at chi-square optimum | 0.00101 |
| L1 optimum distance from published point | 0.0007089 |
| Chi-square optimum distance from published point | 0.00161 |
| Distance between deterministic optima | 0.00092448 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 17000 |
| Retained draws represented here | 81606 |
| Maximum R-hat | 1.00141 |
| Minimum bulk ESS | 8036.22335 |
| Minimum tail ESS | 7091.74029 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.36384 |
| Maximum absolute parameter correlation | 0.90576 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 24.86121 | [24.03063, 25.45686] | 0.02868 |
| std | 2.29835 | [1.08976, 3.37684] | 0.49755 |
| p10 | 22.01958 | [19.91688, 24.00736] | 0.09288 |
| p25 | 23.28712 | [21.67369, 24.64031] | 0.0637 |
| p50 | 24.76406 | [23.79699, 25.41098] | 0.03259 |
| p75 | 26.32086 | [25.80291, 26.58428] | 0.01484 |
| p90 | 27.89289 | [26.86149, 28.58057] | 0.03082 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
