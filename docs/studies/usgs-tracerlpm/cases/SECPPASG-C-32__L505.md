:orphan:

# SECPPASG-C-32__L505

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 77397] | 25799 | 25796 | 25796 | 29008 | [28615, 29448] | 0.01435 |
| fraction_component_1 | [0, 1] | 0.02536 | 0.02519 | 0.02519 | 0.02521 | [0.02448, 0.02591] | 0.02838 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.15987 | 0.02398 | 0.15987 | 0.16099 | 0.15987 | 0.15987 | -1.1574e-15 |
| 14C | 7.50788 | 0.60063 | 7.50788 | 7.50739 | 7.50788 | 7.50788 | 1.8082e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.70646 |
| Relative L1 at L1 optimum (%) | 1.4467e-10 |
| Relative L1 at chi-square optimum (%) | 2.4382e-13 |
| Published chi-square | 0.00218 |
| Chi-square at L1 optimum | 3.2696e-22 |
| Chi-square at chi-square optimum | 2.1258e-28 |
| L1 optimum distance from published point | 0.0001273 |
| Chi-square optimum distance from published point | 0.0001273 |
| Distance between deterministic optima | 1.2643e-13 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00623 |
| Minimum bulk ESS | 1717.21793 |
| Minimum tail ESS | 2078.37529 |
| Mean acceptance rate | 0.00023333 |
| Minimum sampled relative L1 (%) | 0.01684 |
| Maximum absolute parameter correlation | 0.29372 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 28279 | [27906, 28695] | 0.01396 |
| std | 6087.56629 | [5979.54431, 6210.50561] | 0.01897 |
| p10 | 23494 | [23184, 23840] | 0.01396 |
| p25 | 25888 | [25542, 26275] | 0.01416 |
| p50 | 28591 | [28207, 29018] | 0.01419 |
| p75 | 31498 | [31074, 31972] | 0.01425 |
| p90 | 34335 | [33873, 34854] | 0.01428 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
