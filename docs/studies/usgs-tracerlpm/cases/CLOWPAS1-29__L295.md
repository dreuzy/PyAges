:orphan:

# CLOWPAS1-29__L295

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 817.61124] | 272.53708 | 272.49359 | 272.53778 | 411.3263 | [253.55627, 661.97564] | 0.49647 |
| model_parameter_1 | [1e-06, 10] | 0.19842 | 0.19774 | 0.19778 | 0.3523 | [0.17659, 0.64005] | 0.65776 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.04389 | 0.00219 | 0.04388 | 0.04444 | 0.04389 | 0.04389 | 3.0163e-06 |
| 14C | 97 | 19.4 | 97 | 97.00135 | 97 | 96.99953 | 2.6678e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.26212 |
| Relative L1 at L1 optimum (%) | 1.5082e-05 |
| Relative L1 at chi-square optimum (%) | 0.00049168 |
| Published chi-square | 0.06358 |
| Chi-square at L1 optimum | 9.0979e-12 |
| Chi-square at chi-square optimum | 5.9939e-10 |
| L1 optimum distance from published point | 6.1324e-05 |
| Chi-square optimum distance from published point | 4.4985e-05 |
| Distance between deterministic optima | 3.8377e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01202 |
| Minimum bulk ESS | 875.54701 |
| Minimum tail ESS | 705.91932 |
| Mean acceptance rate | 0.36317 |
| Minimum sampled relative L1 (%) | 0.1637 |
| Maximum absolute parameter correlation | 0.99979 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 411.3263 | [253.55627, 661.97564] | 0.49647 |
| std | 345.28921 | [150.65131, 749.31179] | 0.8669 |
| p10 | 121.30863 | [106.78848, 133.06919] | 0.10832 |
| p25 | 184.70103 | [147.90855, 219.71832] | 0.19439 |
| p50 | 306.59837 | [216.13991, 411.13167] | 0.31799 |
| p75 | 519.01575 | [317.718, 806.69428] | 0.47106 |
| p90 | 828.1361 | [447.2078, 1476.76577] | 0.62161 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
