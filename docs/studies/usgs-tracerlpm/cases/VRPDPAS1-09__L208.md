:orphan:

# VRPDPAS1-09__L208

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6+14C |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 12.15447 | 11.42365 | 12.48708 | 11.47804 | [10.90515, 12.17028] | 0.05511 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 5.10611 | 3.59886 | 4.86877 | 4.94236 | 5.10611 | 4.8677 | 4.0942e-11 |
| 14C | 40.69296 | 2.03465 | 40.62542 | 40.5413 | 40.35793 | 40.6251 | -0.16466 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.57961 |
| Relative L1 at L1 optimum (%) | 0.82331 |
| Relative L1 at chi-square optimum (%) | 4.8359 |
| Published chi-square | 0.00763 |
| Chi-square at L1 optimum | 0.02711 |
| Chi-square at chi-square optimum | 0.0055 |
| L1 optimum distance from published point | 0.00731 |
| Chi-square optimum distance from published point | 0.00333 |
| Distance between deterministic optima | 0.01064 |
| Classification | dépendance modérée à la fonction objectif |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00375 |
| Minimum bulk ESS | 3475.6791 |
| Minimum tail ESS | 3871.06984 |
| Mean acceptance rate | 0.568 |
| Minimum sampled relative L1 (%) | 0.82461 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 11.47804 | [10.90515, 12.17028] | 0.05511 |
| std | 1.62324 | [1.54222, 1.72114] | 0.05511 |
| p10 | 9.48785 | [9.01429, 10.06006] | 0.05511 |
| p25 | 10.33362 | [9.81785, 10.95684] | 0.05511 |
| p50 | 11.36458 | [10.79735, 12.04997] | 0.05511 |
| p75 | 12.49876 | [11.87492, 13.25256] | 0.05511 |
| p90 | 13.61398 | [12.93448, 14.43504] | 0.05511 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
