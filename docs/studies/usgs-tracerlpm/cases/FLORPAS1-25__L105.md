:orphan:

# FLORPAS1-25__L105

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
| LPM | BMM-DM-DM |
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
| c1__mean_age | [0.01, 143.88924] | 47.96308 | 55.99055 | 55.99055 | 53.06968 | [48.46097, 56.37653] | 0.07458 |
| fraction_component_1 | [0, 1] | 0.20084 | 0.2283 | 0.2283 | 0.20941 | [0.19859, 0.23256] | 0.08112 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.13793 | 0.11379 | 1.13793 | 1.10216 | 1.13793 | 1.13793 | -1.0134e-07 |
| 14C | 32.6 | 6.52 | 32.6 | 32.62374 | 32.6 | 32.6 | 6.9311e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.2161 |
| Relative L1 at L1 optimum (%) | 1.0134e-06 |
| Relative L1 at chi-square optimum (%) | 1.0657e-08 |
| Published chi-square | 0.09881 |
| Chi-square at L1 optimum | 1.027e-14 |
| Chi-square at chi-square optimum | 2.5832e-19 |
| L1 optimum distance from published point | 0.04397 |
| Chi-square optimum distance from published point | 0.04397 |
| Distance between deterministic optima | 1.5012e-09 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00932 |
| Minimum bulk ESS | 630.49494 |
| Minimum tail ESS | 1226.33548 |
| Mean acceptance rate | 0.13887 |
| Minimum sampled relative L1 (%) | 0.02708 |
| Maximum absolute parameter correlation | 0.84809 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23729 | [23036, 24052] | 0.02141 |
| std | 12756 | [12538, 13185] | 0.02537 |
| p10 | 52.29926 | [47.8845, 54.44629] | 0.06273 |
| p25 | 23609 | [22423, 23980] | 0.03296 |
| p50 | 28319 | [28116, 28410] | 0.00518 |
| p75 | 31777 | [31657, 31831] | 0.00272 |
| p90 | 34897 | [34808, 34937] | 0.00186 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
