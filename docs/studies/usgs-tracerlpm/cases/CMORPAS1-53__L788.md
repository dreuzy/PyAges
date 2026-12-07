:orphan:

# CMORPAS1-53__L788

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1.277e+05] | 42566 | 42389 | 42389 | 42395 | [42183, 42626] | 0.00523 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.07071 | 0.10707 | 1.07071 | 1.04752 | 1.07071 | 1.07071 | 2.9033e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.16594 |
| Relative L1 at L1 optimum (%) | 2.9033e-13 |
| Relative L1 at chi-square optimum (%) | 2.0738e-14 |
| Published chi-square | 0.04691 |
| Chi-square at L1 optimum | 8.4293e-28 |
| Chi-square at chi-square optimum | 4.3007e-30 |
| L1 optimum distance from published point | 0.00139 |
| Chi-square optimum distance from published point | 0.00139 |
| Distance between deterministic optima | 5.6978e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00469 |
| Minimum bulk ESS | 1211.49271 |
| Minimum tail ESS | 1366.47964 |
| Mean acceptance rate | 0.74113 |
| Minimum sampled relative L1 (%) | 0.00025794 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 42395 | [42183, 42626] | 0.00523 |
| std | 5995.51607 | [5965.54244, 6028.26446] | 0.00523 |
| p10 | 35044 | [34869, 35235] | 0.00523 |
| p25 | 38168 | [37977, 38376] | 0.00523 |
| p50 | 41976 | [41766, 42205] | 0.00523 |
| p75 | 46165 | [45934, 46417] | 0.00523 |
| p90 | 50284 | [50033, 50559] | 0.00523 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
