:orphan:

# METXPAS1-16__L340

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
| c2__mean_age | [0.01, 3096.89754] | 1032.29918 | 1032.23088 | 1032.23088 | 1089.08106 | [878.81632, 1308.87438] | 0.19744 |
| fraction_component_1 | [0, 1] | 0.03565 | 0.03508 | 0.03508 | 0.03512 | [0.03407, 0.03607] | 0.02844 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.12853 | 0.01285 | 0.12853 | 0.13062 | 0.12853 | 0.12853 | 6.4786e-15 |
| 14C | 87.11605 | 8.71161 | 87.11605 | 87.11609 | 87.11605 | 87.11605 | 3.2625e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.62694 |
| Relative L1 at L1 optimum (%) | 9.7411e-14 |
| Relative L1 at chi-square optimum (%) | 4.8938e-14 |
| Published chi-square | 0.02647 |
| Chi-square at L1 optimum | 5.2616e-29 |
| Chi-square at chi-square optimum | 2.3949e-29 |
| L1 optimum distance from published point | 0.00040382 |
| Chi-square optimum distance from published point | 0.00040382 |
| Distance between deterministic optima | 4.4648e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00335 |
| Minimum bulk ESS | 1884.32034 |
| Minimum tail ESS | 2423.53474 |
| Mean acceptance rate | 0.02123 |
| Minimum sampled relative L1 (%) | 0.15088 |
| Maximum absolute parameter correlation | 0.01611 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1050.42595 | [848.35439, 1262.73393] | 0.19724 |
| std | 250.38595 | [202.26044, 301.89457] | 0.19896 |
| p10 | 873.06557 | [705.11722, 1049.55756] | 0.19726 |
| p25 | 968.14363 | [781.49331, 1163.71315] | 0.1974 |
| p50 | 1071.36423 | [864.60793, 1287.57482] | 0.1974 |
| p75 | 1181.1773 | [953.1915, 1419.55217] | 0.19741 |
| p90 | 1288.01855 | [1039.39232, 1547.9567] | 0.19742 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
