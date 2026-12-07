:orphan:

# CLOWPAS1-43__L309

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 272.85912] | 90.95304 | 89.72307 | 89.72307 | 89.70221 | [86.8401, 92.80825] | 0.03327 |
| model_parameter_1 | [1e-06, 10] | 0.16591 | 0.17632 | 0.17632 | 0.17637 | [0.16074, 0.1927] | 0.09058 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.59561 | 0.07978 | 1.59561 | 1.57323 | 1.59561 | 1.59561 | 4.8419e-09 |
| SF6 | 0.67164 | 0.14655 | 0.67164 | 0.6847 | 0.67164 | 0.67164 | 1.526e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.34738 |
| Relative L1 at L1 optimum (%) | 5.7506e-08 |
| Relative L1 at chi-square optimum (%) | 7.1924e-07 |
| Published chi-square | 0.08665 |
| Chi-square at L1 optimum | 2.5773e-17 |
| Chi-square at chi-square optimum | 1.5395e-15 |
| L1 optimum distance from published point | 0.00327 |
| Chi-square optimum distance from published point | 0.00327 |
| Distance between deterministic optima | 6.7275e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted ESS extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 16000 |
| Retained draws represented here | 76806 |
| Maximum R-hat | 1.00157 |
| Minimum bulk ESS | 14236 |
| Minimum tail ESS | 15788 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.03061 |
| Maximum absolute parameter correlation | 0.90346 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 89.70221 | [86.8401, 92.80825] | 0.03327 |
| std | 76.26463 | [72.87014, 79.8598] | 0.04583 |
| p10 | 21.4926 | [21.09647, 21.89532] | 0.01858 |
| p25 | 35.39963 | [34.7829, 36.06525] | 0.01811 |
| p50 | 66.30859 | [64.45562, 68.33907] | 0.02928 |
| p75 | 119.17669 | [115.00728, 123.65386] | 0.03628 |
| p90 | 189.0476 | [181.77702, 196.83498] | 0.03983 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
