:orphan:

# PDBRPAS1-29__L610

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 27.74939 | 28.1657 | 74.12373 | 76.05224 | [69.16083, 87.4944] | 0.12053 |
| model_parameter_1 | [1e-06, 10] | 0.03393 | 0.03535 | 1.10838 | 1.16377 | [0.98786, 1.44129] | 0.19481 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.60815 | 0.26082 | 2.60816 | 2.53916 | 2.60815 | 2.60815 | -7.6389e-07 |
| SF6 | 2.00383 | 1.60014 | 2.00383 | 2.05834 | 2.00383 | 2.00383 | -1.1859e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.3659 |
| Relative L1 at L1 optimum (%) | 7.7336e-06 |
| Relative L1 at chi-square optimum (%) | 4.0118e-08 |
| Published chi-square | 0.07114 |
| Chi-square at L1 optimum | 5.8353e-13 |
| Chi-square at chi-square optimum | 2.5416e-19 |
| L1 optimum distance from published point | 0.00295 |
| Chi-square optimum distance from published point | 0.33663 |
| Distance between deterministic optima | 0.33374 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00656 |
| Minimum bulk ESS | 1567.644 |
| Minimum tail ESS | 2005.78706 |
| Mean acceptance rate | 0.61603 |
| Minimum sampled relative L1 (%) | 0.10607 |
| Maximum absolute parameter correlation | 0.96327 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 76.05224 | [69.16083, 87.4944] | 0.12053 |
| std | 116.03159 | [97.56563, 148.12944] | 0.21789 |
| p10 | 9.72849 | [9.26403, 10.1513] | 0.0456 |
| p25 | 17.23022 | [16.66397, 17.75516] | 0.03167 |
| p50 | 36.38264 | [35.25798, 37.7148] | 0.03376 |
| p75 | 84.2436 | [79.03709, 92.10685] | 0.07757 |
| p90 | 181.71168 | [163.12564, 211.48468] | 0.13307 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
