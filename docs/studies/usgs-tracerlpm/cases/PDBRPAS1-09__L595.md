:orphan:

# PDBRPAS1-09__L595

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
| mean_age | [0.01, 100] | 20.7039 | 24.5058 | 24.0877 | 88.74269 | [73.73051, 97.00865] | 0.13116 |
| model_parameter_1 | [1e-06, 10] | 0.00325 | 0.10857 | 0.25237 | 2.80293 | [2.29276, 3.09581] | 0.14325 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.50157 | 0.45016 | 2.94063 | 2.92315 | 3.71145 | 3.98097 | -1.7552 |
| 3He(trit) | 21.65 | 4.33 | 6.47127 | 6.43641 | 21.65 | 23.96759 | -3.1575e-08 |
| SF6 | 2.85622 | 0.67624 | 3.18961 | 3.24812 | 2.85688 | 3.31449 | 0.00096991 |
| 14C | 108.7815 | 21.7563 | 111.92069 | 111.73085 | 116.36176 | 114.08276 | 0.34842 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 121.76633 |
| Relative L1 at L1 optimum (%) | 24.54335 |
| Relative L1 at chi-square optimum (%) | 43.18729 |
| Published chi-square | 24.99377 |
| Chi-square at L1 optimum | 3.20214 |
| Chi-square at chi-square optimum | 2.14254 |
| L1 optimum distance from published point | 0.0279 |
| Chi-square optimum distance from published point | 0.02971 |
| Distance between deterministic optima | 0.01059 |
| Classification | dépendance modérée à la fonction objectif |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0045 |
| Minimum bulk ESS | 1582.84568 |
| Minimum tail ESS | 913.78105 |
| Mean acceptance rate | 0.73053 |
| Minimum sampled relative L1 (%) | 26.31168 |
| Maximum absolute parameter correlation | 0.93886 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 88.74269 | [73.73051, 97.00865] | 0.13116 |
| std | 209.86593 | [158.43555, 240.4473] | 0.19539 |
| p10 | 5.30604 | [5.03508, 5.54972] | 0.0485 |
| p25 | 10.11234 | [9.55824, 10.50665] | 0.04689 |
| p50 | 24.6914 | [23.11201, 25.61407] | 0.05067 |
| p75 | 72.93637 | [65.72733, 76.71294] | 0.07531 |
| p90 | 209.82968 | [177.38678, 226.94504] | 0.11809 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
