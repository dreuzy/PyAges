:orphan:

# PDBRPAS1-49__L624

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 20.56068 | 67.4042 | 67.40419 | 70.42812 | [60.65994, 85.81672] | 0.1786 |
| model_parameter_1 | [1e-06, 10] | 0.09598 | 0.61567 | 0.61567 | 1.06102 | [0.49388, 2.80015] | 1.08682 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.37931 | 0.43793 | 4.37931 | 4.32124 | 4.37931 | 4.37931 | -1.4907e-11 |
| 14C | 113.16985 | 22.63397 | 113.16985 | 112.94842 | 113.16985 | 113.16985 | 5.9335e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.52172 |
| Relative L1 at L1 optimum (%) | 1.1868e-06 |
| Relative L1 at chi-square optimum (%) | 3.0023e-11 |
| Published chi-square | 0.01768 |
| Chi-square at L1 optimum | 3.5206e-15 |
| Chi-square at chi-square optimum | 1.9312e-24 |
| L1 optimum distance from published point | 0.3333 |
| Chi-square optimum distance from published point | 0.3333 |
| Distance between deterministic optima | 6.5436e-08 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00765 |
| Minimum bulk ESS | 1294.7613 |
| Minimum tail ESS | 852.42676 |
| Mean acceptance rate | 0.4842 |
| Minimum sampled relative L1 (%) | 0.09986 |
| Maximum absolute parameter correlation | 0.60852 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 70.42812 | [60.65994, 85.81672] | 0.1786 |
| std | 94.05572 | [67.26321, 200.31974] | 0.70733 |
| p10 | 8.66594 | [5.00155, 16.72637] | 0.67649 |
| p25 | 15.05757 | [9.50685, 26.89642] | 0.57744 |
| p50 | 31.4846 | [22.87361, 48.42152] | 0.40572 |
| p75 | 73.16275 | [64.84335, 91.27046] | 0.1806 |
| p90 | 158.07339 | [138.82046, 201.07405] | 0.19691 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
