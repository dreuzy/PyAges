:orphan:

# FLORPAS1-15__L120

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
| c2__mean_age | [0.01, 43381] | 14460 | 14469 | 14469 | 14464 | [14063, 14886] | 0.02847 |
| fraction_component_1 | [0, 1] | 0.05923 | 0.0596 | 0.0596 | 0.05956 | [0.05786, 0.0614] | 0.02968 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.1348 | 0.01348 | 0.1348 | 0.13396 | 0.1348 | 0.1348 | -4.7359e-14 |
| 14C | 27 | 5.4 | 27 | 26.98626 | 27 | 27 | 1.3158e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.67101 |
| Relative L1 at L1 optimum (%) | 4.999e-13 |
| Relative L1 at chi-square optimum (%) | 3.3749e-14 |
| Published chi-square | 0.00385 |
| Chi-square at L1 optimum | 2.2446e-27 |
| Chi-square at chi-square optimum | 4.6726e-30 |
| L1 optimum distance from published point | 0.00029731 |
| Chi-square optimum distance from published point | 0.00029731 |
| Distance between deterministic optima | 6.8118e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00686 |
| Minimum bulk ESS | 1744.07366 |
| Minimum tail ESS | 1925.86267 |
| Mean acceptance rate | 0.0144 |
| Minimum sampled relative L1 (%) | 0.15476 |
| Maximum absolute parameter correlation | 0.19233 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13607 | [13230, 14001] | 0.0283 |
| std | 3957.07944 | [3825.73172, 4096.66713] | 0.03423 |
| p10 | 11252 | [10938, 11573] | 0.02821 |
| p25 | 12735 | [12386, 13107] | 0.02829 |
| p50 | 14160 | [13770, 14576] | 0.02846 |
| p75 | 15641 | [15210, 16099] | 0.02845 |
| p90 | 17070 | [16599, 17570] | 0.02844 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
