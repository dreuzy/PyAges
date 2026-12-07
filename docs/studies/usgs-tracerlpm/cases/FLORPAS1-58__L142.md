:orphan:

# FLORPAS1-58__L142

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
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
| c2__mean_age | [0.01, 2.2052e+05] | 73507 | 1.5238e+05 | 1.5238e+05 | 1.4139e+05 | [80611, 2.0092e+05] | 0.42546 |
| fraction_component_1 | [0, 1] | 0.04131 | 0.03458 | 0.04121 | 0.03615 | [0.03458, 0.03975] | 0.07159 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.12853 | 0.01285 | 0.12003 | 0.121 | 0.10129 | 0.12071 | -2.11945 |
| 14C | 3.51 | 0.702 | 4.23478 | 4.19469 | 3.51 | 4.18306 | 5.0608e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 25.36167 |
| Relative L1 at L1 optimum (%) | 21.19453 |
| Relative L1 at chi-square optimum (%) | 25.25868 |
| Published chi-square | 1.29408 |
| Chi-square at L1 optimum | 4.49208 |
| Chi-square at chi-square optimum | 1.2893 |
| L1 optimum distance from published point | 0.25294 |
| Chi-square optimum distance from published point | 0.2529 |
| Distance between deterministic optima | 0.00469 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00183 |
| Minimum bulk ESS | 2306.84074 |
| Minimum tail ESS | 1677.02138 |
| Mean acceptance rate | 0.00053333 |
| Minimum sampled relative L1 (%) | 21.19482 |
| Maximum absolute parameter correlation | 0.01428 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1.3615e+05 | [77640, 1.9344e+05] | 0.42528 |
| std | 33058 | [18925, 47055] | 0.42548 |
| p10 | 1.1317e+05 | [64536, 1.608e+05] | 0.42528 |
| p25 | 1.2558e+05 | [71646, 1.785e+05] | 0.42545 |
| p50 | 1.3902e+05 | [79294, 1.9755e+05] | 0.42533 |
| p75 | 1.5329e+05 | [87426, 2.1784e+05] | 0.42537 |
| p90 | 1.6717e+05 | [95331, 2.3757e+05] | 0.42542 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
