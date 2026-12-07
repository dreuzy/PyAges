:orphan:

# CVALPAS1-03__L1121

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CVALPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 160.40342] | 53.46781 | 53.7347 | 53.7347 | 47.97961 | [13.72476, 55.88511] | 0.43936 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 93.09399 | 4.6547 | 93.09399 | 93.29821 | 93.09399 | 93.09399 | -1.1907e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.21937 |
| Relative L1 at L1 optimum (%) | 5.9534e-13 |
| Relative L1 at chi-square optimum (%) | 3.2057e-13 |
| Published chi-square | 0.00192 |
| Chi-square at L1 optimum | 1.4177e-26 |
| Chi-square at chi-square optimum | 4.1105e-27 |
| L1 optimum distance from published point | 0.00166 |
| Chi-square optimum distance from published point | 0.00166 |
| Distance between deterministic optima | 5.759e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00418 |
| Minimum bulk ESS | 2088.99449 |
| Minimum tail ESS | 3887.71772 |
| Mean acceptance rate | 0.3058 |
| Minimum sampled relative L1 (%) | 0.00035213 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 47.97961 | [13.72476, 55.88511] | 0.43936 |
| std | 11.50801 | [3.29191, 13.40416] | 0.43936 |
| p10 | 32.31119 | [9.24274, 37.63504] | 0.43936 |
| p25 | 37.9505 | [10.85589, 44.20352] | 0.43936 |
| p50 | 47.68086 | [13.6393, 55.53713] | 0.43936 |
| p75 | 57.85871 | [16.55071, 67.39197] | 0.43936 |
| p90 | 64.19792 | [18.36407, 74.77567] | 0.43936 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
