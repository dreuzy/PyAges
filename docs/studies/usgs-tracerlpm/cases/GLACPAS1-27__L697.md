:orphan:

# GLACPAS1-27__L697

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
| c2__mean_age | [0.01, 2.9925e+05] | 99750 | 25066 | 25066 | 1.3601e+05 | [28904, 2.6125e+05] | 0.85413 |
| fraction_component_1 | [0, 1] | 0.51398 | 0.5056 | 0.5056 | 0.51639 | [0.50308, 0.53391] | 0.02986 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 7.69279 | 0.76928 | 7.97227 | 7.82022 | 7.69279 | 7.69279 | -1.1546e-15 |
| 14C | 70 | 7 | 67.25683 | 67.20864 | 70 | 70 | 1.1416e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.64416 |
| Relative L1 at L1 optimum (%) | 1.1416e-07 |
| Relative L1 at chi-square optimum (%) | 2.0247e-10 |
| Published chi-square | 0.18645 |
| Chi-square at L1 optimum | 1.3033e-16 |
| Chi-square at chi-square optimum | 2.3573e-22 |
| L1 optimum distance from published point | 0.17657 |
| Chi-square optimum distance from published point | 0.17657 |
| Distance between deterministic optima | 4.5394e-10 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00555 |
| Minimum bulk ESS | 1043.31521 |
| Minimum tail ESS | 662.92536 |
| Mean acceptance rate | 0.00133 |
| Minimum sampled relative L1 (%) | 0.134 |
| Maximum absolute parameter correlation | 0.2448 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 65200 | [14038, 1.2448e+05] | 0.84694 |
| std | 69196 | [14705, 1.329e+05] | 0.85404 |
| p10 | 36.92064 | [36.7898, 37.02693] | 0.00321 |
| p25 | 44.3649 | [43.85937, 44.78417] | 0.01042 |
| p50 | 90.83293 | [79.2732, 118.28167] | 0.21473 |
| p75 | 1.3375e+05 | [28449, 2.5628e+05] | 0.85167 |
| p90 | 1.5093e+05 | [32144, 2.8959e+05] | 0.85289 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
