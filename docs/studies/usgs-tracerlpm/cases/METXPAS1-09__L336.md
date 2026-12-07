:orphan:

# METXPAS1-09__L336

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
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
| c2__mean_age | [0.01, 1.258e+05] | 41932 | 41815 | 41815 | 92536 | [66884, 1.1828e+05] | 0.27769 |
| fraction_component_1 | [0, 1] | 0.05404 | 0.05445 | 0.05445 | 0.01686 | [0.0164, 0.01755] | 0.03427 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.15361 | 0.01536 | 0.15361 | 0.15244 | 0.15361 | 0.15361 | -1.0842e-14 |
| 14C | 1.73366 | 0.17337 | 1.73366 | 1.71291 | 1.73366 | 1.73366 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.95441 |
| Relative L1 at L1 optimum (%) | 1.0842e-13 |
| Relative L1 at chi-square optimum (%) | 8.4537e-12 |
| Published chi-square | 0.02006 |
| Chi-square at L1 optimum | 1.1754e-28 |
| Chi-square at chi-square optimum | 6.5659e-25 |
| L1 optimum distance from published point | 0.00071756 |
| Chi-square optimum distance from published point | 0.00071756 |
| Distance between deterministic optima | 3.8599e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00374 |
| Minimum bulk ESS | 1542.42185 |
| Minimum tail ESS | 1563.59222 |
| Mean acceptance rate | 0.00043333 |
| Minimum sampled relative L1 (%) | 69.1934 |
| Maximum absolute parameter correlation | 0.22328 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 90964 | [65719, 1.1634e+05] | 0.27824 |
| std | 17662 | [12755, 22565] | 0.27772 |
| p10 | 75485 | [54534, 96538] | 0.27823 |
| p25 | 82850 | [59849, 1.0589e+05] | 0.27788 |
| p50 | 91354 | [66012, 1.1676e+05] | 0.27777 |
| p75 | 1.0058e+05 | [72688, 1.2855e+05] | 0.2777 |
| p90 | 1.0961e+05 | [79218, 1.4009e+05] | 0.27768 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
