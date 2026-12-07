:orphan:

# GLACPAS1-67__L674

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 14.7762 | 14.78138 | 14.5197 | 14.73765 | [14.14494, 15.62595] | 0.05025 |
| model_parameter_1 | [1e-06, 10] | 0.73754 | 0.71504 | 0.65176 | 0.70578 | [0.5739, 0.92248] | 0.24694 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.94044 | 0.69404 | 6.94043 | 6.86324 | 6.87866 | 6.94044 | -0.08902 |
| 3He(trit) | 14.78905 | 2.95781 | 14.78905 | 14.55001 | 14.78905 | 14.78905 | -1.5295e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.72866 |
| Relative L1 at L1 optimum (%) | 0.89016 |
| Relative L1 at chi-square optimum (%) | 3.2408e-10 |
| Published chi-square | 0.0189 |
| Chi-square at L1 optimum | 0.00792 |
| Chi-square at chi-square optimum | 4.9187e-22 |
| L1 optimum distance from published point | 0.00159 |
| Chi-square optimum distance from published point | 0.00633 |
| Distance between deterministic optima | 0.00484 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01445 |
| Minimum bulk ESS | 764.43254 |
| Minimum tail ESS | 721.67211 |
| Mean acceptance rate | 0.1184 |
| Minimum sampled relative L1 (%) | 0.09125 |
| Maximum absolute parameter correlation | 0.94335 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14.73765 | [14.14494, 15.62595] | 0.05025 |
| std | 8.64277 | [8.08207, 9.02494] | 0.05455 |
| p10 | 7.0074 | [6.11755, 8.32157] | 0.15726 |
| p25 | 8.57765 | [7.76301, 9.80662] | 0.11912 |
| p50 | 12.09129 | [11.40074, 13.10911] | 0.07064 |
| p75 | 18.07675 | [17.60167, 18.77465] | 0.03244 |
| p90 | 26.00403 | [25.69567, 26.35526] | 0.01268 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
