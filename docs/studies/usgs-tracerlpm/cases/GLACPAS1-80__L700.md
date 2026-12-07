:orphan:

# GLACPAS1-80__L700

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__model_parameter_1 | [1e-06, 10] | 0.85137 | 0.71277 | 0.71277 | 0.71505 | [0.46024, 0.95129] | 0.34337 |
| c2__mean_age | [0.01, 7638.66344] | 2546.22115 | 2659.54878 | 2659.54878 | 2734.62269 | [2097.83283, 3807.0858] | 0.31252 |
| fraction_component_1 | [0, 1] | 0.46249 | 0.46959 | 0.46959 | 0.47042 | [0.45564, 0.49288] | 0.03958 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.01881 | 0.30188 | 3.01881 | 2.98179 | 3.01881 | 3.01881 | -7.3407e-13 |
| SF6 | 2.01953 | 0.40391 | 2.01953 | 2.04868 | 2.01953 | 2.01953 | 2.2479e-11 |
| 14C | 90 | 9 | 90 | 89.91361 | 90 | 90 | -1.6406e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.76572 |
| Relative L1 at L1 optimum (%) | 4.7333e-10 |
| Relative L1 at chi-square optimum (%) | 2.5876e-11 |
| Published chi-square | 0.02034 |
| Chi-square at L1 optimum | 5.0853e-22 |
| Chi-square at chi-square optimum | 3.5983e-24 |
| L1 optimum distance from published point | 0.01242 |
| Chi-square optimum distance from published point | 0.01242 |
| Distance between deterministic optima | 1.1062e-12 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4000 |
| Retained draws represented here | 19206 |
| Maximum R-hat | 1.01742 |
| Minimum bulk ESS | 402.98018 |
| Minimum tail ESS | 249.51623 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.17869 |
| Maximum absolute parameter correlation | 0.79197 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1454.76955 | [1137.91332, 1954.12683] | 0.28053 |
| std | 1383.13436 | [1059.05853, 1925.74762] | 0.31331 |
| p10 | 5.55898 | [4.70119, 7.03089] | 0.20954 |
| p25 | 12.93979 | [12.01293, 14.26325] | 0.08695 |
| p50 | 2044.92179 | [1284.45102, 2648.03177] | 0.33341 |
| p75 | 2734.0348 | [2101.40051, 3778.84962] | 0.30677 |
| p90 | 3067.07805 | [2354.54731, 4245.77433] | 0.30831 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
