:orphan:

# SECPPASG-C-54__L509

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 287.05124] | 95.68375 | 95.68341 | 94.30879 | 20.14969 | [18.03139, 24.74545] | 0.1666 |
| model_parameter_1 | [1e-06, 10] | 0.23959 | 0.26434 | 0.24735 | 4.88701 | [2.82551, 8.47336] | 0.57784 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.45 | 0.245 | 2.45226 | 2.41831 | 2.45 | 2.45166 | -9.792e-09 |
| 14C | 113.38381 | 22.67676 | 110.82072 | 110.817 | 111.00047 | 111.01849 | -0.1051 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.55735 |
| Relative L1 at L1 optimum (%) | 2.10201 |
| Relative L1 at chi-square optimum (%) | 2.15407 |
| Published chi-square | 0.02954 |
| Chi-square at L1 optimum | 0.01105 |
| Chi-square at chi-square optimum | 0.01093 |
| L1 optimum distance from published point | 0.00175 |
| Chi-square optimum distance from published point | 0.00343 |
| Distance between deterministic optima | 0.00359 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00898 |
| Minimum bulk ESS | 537.86761 |
| Minimum tail ESS | 316.46153 |
| Mean acceptance rate | 0.12957 |
| Minimum sampled relative L1 (%) | 0.19207 |
| Maximum absolute parameter correlation | 0.54407 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20.14969 | [18.03139, 24.74545] | 0.1666 |
| std | 3.4663 | [2.00189, 5.5737] | 0.51522 |
| p10 | 17.22665 | [14.46443, 19.37365] | 0.14249 |
| p25 | 17.94092 | [15.63779, 21.19571] | 0.1549 |
| p50 | 19.16973 | [17.09623, 23.12226] | 0.15718 |
| p75 | 21.36124 | [19.04815, 26.84476] | 0.18249 |
| p90 | 24.47674 | [21.28202, 31.6798] | 0.2124 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
