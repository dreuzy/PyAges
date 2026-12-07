:orphan:

# CMORPAS1-34__L766

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 4He |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 2.8605e+05] | 95350 | 95281 | 95281 | 95240 | [92611, 97721] | 0.02683 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 1.8027e-05 | 3.6054e-06 | 1.804e-05 | 1.804e-05 | 1.8027e-05 | 1.8027e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.07173 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 1.2864e-05 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00023894 |
| Chi-square optimum distance from published point | 0.00023894 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.0049 |
| Minimum bulk ESS | 1371.14602 |
| Minimum tail ESS | 1689.2947 |
| Mean acceptance rate | 0.7247 |
| Minimum sampled relative L1 (%) | 0.0001732 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 95240 | [92611, 97721] | 0.02683 |
| std | 13469 | [13097, 13820] | 0.02683 |
| p10 | 78726 | [76553, 80777] | 0.02683 |
| p25 | 85744 | [83377, 87978] | 0.02683 |
| p50 | 94299 | [91696, 96755] | 0.02683 |
| p75 | 1.0371e+05 | [1.0085e+05, 1.0641e+05] | 0.02683 |
| p90 | 1.1296e+05 | [1.0985e+05, 1.1591e+05] | 0.02683 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
