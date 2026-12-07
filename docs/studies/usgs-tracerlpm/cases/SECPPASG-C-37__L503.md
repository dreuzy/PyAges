:orphan:

# SECPPASG-C-37__L503

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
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
| mean_age | [0.01, 554.5729] | 184.85763 | 181.72426 | 181.72426 | 182.19431 | [175.9889, 190.25735] | 0.03916 |
| model_parameter_1 | [1e-06, 10] | 0.03002 | 0.03382 | 0.03382 | 0.03337 | [0.02695, 0.03955] | 0.1887 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.05 | 0.0525 | 1.05 | 1.03782 | 1.05 | 1.05 | 9.8321e-09 |
| SF6 | 0.53233 | 0.22328 | 0.53233 | 0.54081 | 0.53233 | 0.53233 | 1.949e-07 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.75256 |
| Relative L1 at L1 optimum (%) | 8.2239e-06 |
| Relative L1 at chi-square optimum (%) | 5.8776e-11 |
| Published chi-square | 0.05523 |
| Chi-square at L1 optimum | 3.8082e-14 |
| Chi-square at chi-square optimum | 4.1624e-23 |
| L1 optimum distance from published point | 0.004 |
| Chi-square optimum distance from published point | 0.004 |
| Distance between deterministic optima | 1.6936e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01775 |
| Minimum bulk ESS | 1894.92133 |
| Minimum tail ESS | 2020.67065 |
| Mean acceptance rate | 0.00737 |
| Minimum sampled relative L1 (%) | 0.08817 |
| Maximum absolute parameter correlation | 0.86164 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 182.19431 | [175.9889, 190.25735] | 0.03916 |
| std | 176.32908 | [169.4542, 185.06528] | 0.04427 |
| p10 | 24.48636 | [24.00232, 24.99943] | 0.02036 |
| p25 | 56.60891 | [55.17192, 58.42963] | 0.02877 |
| p50 | 128.11023 | [123.97317, 133.45087] | 0.03699 |
| p75 | 250.33911 | [241.45733, 261.75938] | 0.04055 |
| p90 | 411.90085 | [396.56669, 431.28233] | 0.04214 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
