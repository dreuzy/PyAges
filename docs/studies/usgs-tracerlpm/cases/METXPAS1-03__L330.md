:orphan:

# METXPAS1-03__L330

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 18238] | 6079.45112 | 6081.74495 | 6081.74495 | 6897.39613 | [6609.57638, 7196.46469] | 0.04254 |
| fraction_component_1 | [0, 1] | 0.05959 | 0.06159 | 0.06159 | 0.06158 | [0.05977, 0.06337] | 0.0292 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.17241 | 0.01724 | 0.17241 | 0.16681 | 0.17241 | 0.17241 | -4.1855e-14 |
| 14C | 52.23637 | 5.22364 | 52.23637 | 52.23212 | 52.23637 | 52.23637 | -1.6187e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.25882 |
| Relative L1 at L1 optimum (%) | 2.0372e-12 |
| Relative L1 at chi-square optimum (%) | 2.6958e-12 |
| Published chi-square | 0.10567 |
| Chi-square at L1 optimum | 2.7954e-26 |
| Chi-square at chi-square optimum | 7.181e-26 |
| L1 optimum distance from published point | 0.00142 |
| Chi-square optimum distance from published point | 0.00142 |
| Distance between deterministic optima | 9.2757e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00893 |
| Minimum bulk ESS | 1674.13914 |
| Minimum tail ESS | 2218.58193 |
| Mean acceptance rate | 0.0139 |
| Minimum sampled relative L1 (%) | 0.06379 |
| Maximum absolute parameter correlation | 0.08933 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6474.54715 | [6208.45453, 6753.19024] | 0.04207 |
| std | 1899.67138 | [1815.1162, 1989.15195] | 0.04581 |
| p10 | 5346.69871 | [5128.0676, 5575.625] | 0.04185 |
| p25 | 6067.72411 | [5815.533, 6330.11603] | 0.0424 |
| p50 | 6751.63065 | [6469.1921, 7041.99921] | 0.04242 |
| p75 | 7457.77011 | [7145.64809, 7779.25471] | 0.04248 |
| p90 | 8139.02104 | [7798.79968, 8490.43953] | 0.04249 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
