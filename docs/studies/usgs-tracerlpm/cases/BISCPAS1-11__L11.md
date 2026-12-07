:orphan:

# BISCPAS1-11__L11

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
| mean_age | [0.01, 100] | 15.23392 | 15.23397 | 15.16387 | 15.134 | [14.59631, 15.66793] | 0.0354 |
| model_parameter_1 | [1e-06, 10] | 0.09566 | 0.09861 | 0.10049 | 0.10089 | [0.08611, 0.11585] | 0.14736 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.32288 | 0.13229 | 1.32307 | 1.31425 | 1.31841 | 1.32297 | -0.03384 |
| 3He(trit) | 2.065 | 0.413 | 2.06466 | 2.03488 | 2.065 | 2.06484 | -3.0657e-08 |
| 14C | 69.41117 | 13.88223 | 69.73332 | 69.5921 | 69.60152 | 69.57311 | 0.01371 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.37206 |
| Relative L1 at L1 optimum (%) | 0.61268 |
| Relative L1 at chi-square optimum (%) | 0.24806 |
| Published chi-square | 0.00975 |
| Chi-square at L1 optimum | 0.00133 |
| Chi-square at chi-square optimum | 0.00013671 |
| L1 optimum distance from published point | 0.00020803 |
| Chi-square optimum distance from published point | 0.00060135 |
| Distance between deterministic optima | 0.00051325 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00532 |
| Minimum bulk ESS | 1521.41677 |
| Minimum tail ESS | 1090.60285 |
| Mean acceptance rate | 0.0411 |
| Minimum sampled relative L1 (%) | 0.35053 |
| Maximum absolute parameter correlation | 0.91849 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 15.134 | [14.59631, 15.66793] | 0.0354 |
| std | 6.79627 | [6.46291, 7.07458] | 0.045 |
| p10 | 7.93573 | [7.31341, 8.63437] | 0.08323 |
| p25 | 10.26356 | [9.6116, 10.97361] | 0.06635 |
| p50 | 13.76306 | [13.11181, 14.422] | 0.0476 |
| p75 | 18.49043 | [17.94871, 19.02602] | 0.02913 |
| p90 | 24.05764 | [23.64241, 24.41975] | 0.01616 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
