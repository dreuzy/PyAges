:orphan:

# GLACPAS1-13__L652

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
| mean_age | [0.01, 100] | 18.65046 | 18.40777 | 18.40776 | 18.57499 | [17.79041, 19.81616] | 0.05453 |
| model_parameter_1 | [1e-06, 10] | 0.71918 | 0.64254 | 0.64254 | 0.67272 | [0.52936, 0.93756] | 0.30339 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 7.9 | 1.58 | 7.89999 | 7.80616 | 7.9 | 7.9 | 3.9958e-10 |
| 3He(trit) | 32.46246 | 3.24625 | 32.46245 | 31.94124 | 32.46246 | 32.46246 | 8.5545e-07 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.79346 |
| Relative L1 at L1 optimum (%) | 8.5625e-06 |
| Relative L1 at chi-square optimum (%) | 1.0739e-05 |
| Published chi-square | 0.02931 |
| Chi-square at L1 optimum | 7.3179e-13 |
| Chi-square at chi-square optimum | 2.7023e-13 |
| L1 optimum distance from published point | 0.00568 |
| Chi-square optimum distance from published point | 0.00568 |
| Distance between deterministic optima | 9.1808e-08 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00789 |
| Minimum bulk ESS | 803.41591 |
| Minimum tail ESS | 808.16584 |
| Mean acceptance rate | 0.084 |
| Minimum sampled relative L1 (%) | 0.0571 |
| Maximum absolute parameter correlation | 0.93104 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18.57499 | [17.79041, 19.81616] | 0.05453 |
| std | 11.10924 | [10.18538, 11.64409] | 0.06565 |
| p10 | 8.63306 | [7.39455, 10.64935] | 0.18851 |
| p25 | 10.66192 | [9.51875, 12.5171] | 0.14061 |
| p50 | 15.16744 | [14.22685, 16.65757] | 0.08013 |
| p75 | 22.87416 | [22.26579, 23.78892] | 0.03329 |
| p90 | 33.0384 | [32.67104, 33.41519] | 0.01126 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
