:orphan:

# BISCPAS1-28__L28

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 5.04128 | 5.02006 | 5.04966 | 5.02762 | [4.86474, 5.21902] | 0.03523 |
| model_parameter_1 | [1e-06, 10] | 0.08876 | 1.0001e-06 | 0.00034146 | 0.11081 | [0.02181, 0.27469] | 1.14108 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.89028 | 0.18903 | 1.94994 | 1.94867 | 1.89028 | 1.89037 | 6.3501e-09 |
| 3He(trit) | 0.62 | 0.124 | 0.62745 | 0.6259 | 0.61541 | 0.61989 | -0.03704 |
| 14C | 94.49273 | 18.89855 | 95.35189 | 95.15458 | 95.13401 | 95.15133 | 0.03393 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.74022 |
| Relative L1 at L1 optimum (%) | 1.41939 |
| Relative L1 at chi-square optimum (%) | 0.71891 |
| Published chi-square | 0.09889 |
| Chi-square at L1 optimum | 0.00252 |
| Chi-square at chi-square optimum | 0.00122 |
| L1 optimum distance from published point | 0.00628 |
| Chi-square optimum distance from published point | 0.00625 |
| Distance between deterministic optima | 0.00021072 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0103 |
| Minimum bulk ESS | 850.45568 |
| Minimum tail ESS | 731.28313 |
| Mean acceptance rate | 0.44017 |
| Minimum sampled relative L1 (%) | 1.33944 |
| Maximum absolute parameter correlation | 0.25261 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5.02762 | [4.86474, 5.21902] | 0.03523 |
| std | 2.40172 | [1.03233, 3.79009] | 0.57412 |
| p10 | 2.57716 | [1.71882, 3.70562] | 0.38546 |
| p25 | 3.36091 | [2.52816, 4.20574] | 0.24957 |
| p50 | 4.5561 | [3.98827, 4.88208] | 0.09809 |
| p75 | 6.1563 | [5.53899, 6.49552] | 0.07769 |
| p90 | 8.21801 | [6.34278, 9.80893] | 0.21089 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
