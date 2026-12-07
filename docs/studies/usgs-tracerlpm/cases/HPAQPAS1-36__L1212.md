:orphan:

# HPAQPAS1-36__L1212

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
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
| mean_age | [0.01, 202.00665] | 67.33555 | 67.70601 | 67.70601 | 68.60886 | [8.14553, 162.36793] | 1.12392 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 72.51835 | 7.25184 | 72.51835 | 72.81286 | 72.51835 | 72.51835 | 5.8789e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.40611 |
| Relative L1 at L1 optimum (%) | 5.8789e-14 |
| Relative L1 at chi-square optimum (%) | 5.8789e-14 |
| Published chi-square | 0.00165 |
| Chi-square at L1 optimum | 3.4561e-29 |
| Chi-square at chi-square optimum | 3.4561e-29 |
| L1 optimum distance from published point | 0.00183 |
| Chi-square optimum distance from published point | 0.00183 |
| Distance between deterministic optima | 4.9246e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0036 |
| Minimum bulk ESS | 2107.1609 |
| Minimum tail ESS | 2706.95341 |
| Mean acceptance rate | 0.52333 |
| Minimum sampled relative L1 (%) | 0.00267 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 68.60886 | [8.14553, 162.36793] | 1.12392 |
| std | 9.70276 | [1.15195, 22.96229] | 1.12392 |
| p10 | 56.71269 | [6.73317, 134.21476] | 1.12392 |
| p25 | 61.76821 | [7.33338, 146.17902] | 1.12392 |
| p50 | 67.93066 | [8.06501, 160.76292] | 1.12392 |
| p75 | 74.71014 | [8.8699, 176.80706] | 1.12392 |
| p90 | 81.37626 | [9.66133, 192.58291] | 1.12392 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
