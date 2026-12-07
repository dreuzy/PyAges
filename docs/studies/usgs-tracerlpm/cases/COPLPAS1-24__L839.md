:orphan:

# COPLPAS1-24__L839

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | COPLPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1.2908e+05] | 43026 | 42271 | 42804 | 42308 | [42109, 42592] | 0.00571 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.08637 | 0.10864 | 1.01567 | 0.98933 | 1.08637 | 1.01715 | -2.0439e-15 |
| 4He | 7.1035e-07 | 3.5518e-08 | 6.5198e-07 | 6.5195e-07 | 6.405e-07 | 6.4858e-07 | -1.96664 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 17.15497 |
| Relative L1 at L1 optimum (%) | 9.8332 |
| Relative L1 at chi-square optimum (%) | 15.0682 |
| Published chi-square | 3.50225 |
| Chi-square at L1 optimum | 3.86767 |
| Chi-square at chi-square optimum | 3.43126 |
| L1 optimum distance from published point | 0.00585 |
| Chi-square optimum distance from published point | 0.00172 |
| Distance between deterministic optima | 0.00413 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00273 |
| Minimum bulk ESS | 999.08762 |
| Minimum tail ESS | 1046.18124 |
| Mean acceptance rate | 0.74113 |
| Minimum sampled relative L1 (%) | 9.83323 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 42308 | [42109, 42592] | 0.00571 |
| std | 5983.24898 | [5955.05363, 6023.39082] | 0.00571 |
| p10 | 34972 | [34807, 35207] | 0.00571 |
| p25 | 38090 | [37910, 38345] | 0.00571 |
| p50 | 41890 | [41692, 42171] | 0.00571 |
| p75 | 46070 | [45853, 46379] | 0.00571 |
| p90 | 50181 | [49945, 50518] | 0.00571 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
