:orphan:

# GLACPAS1-70__L690

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EPM-DM |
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
| c2__mean_age | [0.01, 52765] | 17588 | 20029 | 20029 | 25271 | [16773, 44138] | 0.54142 |
| fraction_component_1 | [0, 1] | 0.64776 | 0.65908 | 0.65908 | 0.66381 | [0.64821, 0.68463] | 0.02743 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.67398 | 0.4674 | 4.67397 | 4.59374 | 4.67398 | 4.67398 | 3.4254e-07 |
| 14C | 85 | 8.5 | 85 | 84.98955 | 85 | 85 | -1.0984e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.72914 |
| Relative L1 at L1 optimum (%) | 3.4254e-06 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 0.02948 |
| Chi-square at L1 optimum | 1.1733e-13 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.03367 |
| Chi-square optimum distance from published point | 0.03367 |
| Distance between deterministic optima | 7.6172e-08 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0053 |
| Minimum bulk ESS | 1701.14091 |
| Minimum tail ESS | 2073.85817 |
| Mean acceptance rate | 0.00617 |
| Minimum sampled relative L1 (%) | 0.04218 |
| Maximum absolute parameter correlation | 0.52462 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8470.82678 | [5835.19688, 14254] | 0.49695 |
| std | 12098 | [8071.00479, 20962] | 0.53277 |
| p10 | 34.89838 | [34.73699, 35.02668] | 0.00415 |
| p25 | 44.17776 | [43.63152, 44.61701] | 0.01115 |
| p50 | 71.9791 | [69.31583, 74.26729] | 0.0344 |
| p75 | 22829 | [15265, 39259] | 0.52553 |
| p90 | 26974 | [17962, 46986] | 0.53799 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
