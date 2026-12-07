:orphan:

# BISCPAS1-02__L3

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 19.28009 | 19.26522 | 19.44695 | 19.0667 | [18.59087, 19.95413] | 0.03575 |
| model_parameter_1 | [1e-06, 10] | 0.01114 | 0.00375 | 0.00683 | 0.01259 | [0.00375, 0.02593] | 0.88092 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.13166 | 0.11317 | 1.13229 | 1.11637 | 1.13166 | 1.12104 | 2.0813e-08 |
| 3He(trit) | 2.12 | 0.424 | 2.24325 | 2.21263 | 2.2256 | 2.24562 | 0.24905 |
| SF6 | 3.69654 | 0.73931 | 3.96033 | 4.02899 | 4.03146 | 3.99072 | 0.45302 |
| 14C | 67.25974 | 13.45195 | 65.74961 | 65.62249 | 65.60358 | 65.68023 | -0.12312 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 17.14831 |
| Relative L1 at L1 optimum (%) | 16.50386 |
| Relative L1 at chi-square optimum (%) | 17.17034 |
| Published chi-square | 0.28301 |
| Chi-square at L1 optimum | 0.28242 |
| Chi-square at chi-square optimum | 0.2687 |
| L1 optimum distance from published point | 0.00053271 |
| Chi-square optimum distance from published point | 0.00122 |
| Distance between deterministic optima | 0.0013 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00374 |
| Minimum bulk ESS | 1414.74406 |
| Minimum tail ESS | 1102.95003 |
| Mean acceptance rate | 0.0186 |
| Minimum sampled relative L1 (%) | 15.43584 |
| Maximum absolute parameter correlation | 0.25576 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 19.0667 | [18.59087, 19.95413] | 0.03575 |
| std | 3.06076 | [1.65824, 4.34821] | 0.43943 |
| p10 | 15.53426 | [13.83324, 17.21437] | 0.10883 |
| p25 | 17.07547 | [15.80975, 18.25081] | 0.07148 |
| p50 | 18.81681 | [18.2162, 19.74936] | 0.04074 |
| p75 | 20.97581 | [20.11455, 21.98726] | 0.04464 |
| p90 | 23.19104 | [21.27136, 24.89167] | 0.07805 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
