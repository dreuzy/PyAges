:orphan:

# OZRKPAS1-10__L146

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| mean_age | [0.01, 100] | 15.72363 | 15.72386 | 15.71351 | 15.98116 | [14.42145, 16.88967] | 0.07722 |
| model_parameter_1 | [1e-06, 10] | 0.08998 | 0.09852 | 0.0933 | 0.09122 | [0.07217, 0.133] | 0.33342 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.68966 | 0.26897 | 2.81535 | 2.79545 | 2.82449 | 2.80717 | 0.50129 |
| 3He(trit) | 4.855 | 0.971 | 4.68734 | 4.61813 | 4.855 | 4.70072 | -1.5109e-07 |
| SF6 | 6.18643 | 1.23729 | 4.75581 | 4.82328 | 4.83287 | 4.82921 | -1.09397 |
| 14C | 110.77711 | 22.15542 | 107.68322 | 107.47467 | 107.52155 | 107.48531 | -0.14694 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 33.8279 |
| Relative L1 at L1 optimum (%) | 29.83127 |
| Relative L1 at chi-square optimum (%) | 32.45739 |
| Published chi-square | 1.45024 |
| Chi-square at L1 optimum | 1.46967 |
| Chi-square at chi-square optimum | 1.4415 |
| L1 optimum distance from published point | 0.00060444 |
| Chi-square optimum distance from published point | 0.00024568 |
| Distance between deterministic optima | 0.00037658 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01073 |
| Minimum bulk ESS | 834.23557 |
| Minimum tail ESS | 925.10108 |
| Mean acceptance rate | 0.05093 |
| Minimum sampled relative L1 (%) | 28.54212 |
| Maximum absolute parameter correlation | 0.95965 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 15.98116 | [14.42145, 16.88967] | 0.07722 |
| std | 6.81899 | [6.36729, 7.47818] | 0.08146 |
| p10 | 8.67609 | [6.85714, 9.82315] | 0.17093 |
| p25 | 11.09536 | [9.15534, 12.24475] | 0.13922 |
| p50 | 14.66906 | [12.76069, 15.74784] | 0.10182 |
| p75 | 19.42254 | [17.87353, 20.27755] | 0.06189 |
| p90 | 24.92837 | [24.067, 25.44993] | 0.02774 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
