:orphan:

# VRPDPAS1-30__L214

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.78302 | 1.44988 | 10.78322 | 1.44206 | [1.39072, 1.47369] | 0.02877 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.65517 | 0.03655 | 3.65751 | 3.65742 | 5.66781 | 3.65738 | 55.06278 |
| 3He(trit) | 0.48684 | 1.28824 | 3.03043 | 3.02868 | 0.48684 | 3.02873 | 4.3091e-16 |
| 14C | 71.8763 | 3.59381 | 72.08227 | 71.95845 | 67.94223 | 71.95854 | -1.09468 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 522.28624 |
| Relative L1 at L1 optimum (%) | 60.53617 |
| Relative L1 at chi-square optimum (%) | 522.29417 |
| Published chi-square | 3.89746 |
| Chi-square at L1 optimum | 3033.10815 |
| Chi-square at chi-square optimum | 3.89746 |
| L1 optimum distance from published point | 0.09334 |
| Chi-square optimum distance from published point | 2.0341e-06 |
| Distance between deterministic optima | 0.09334 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00215 |
| Minimum bulk ESS | 3415.76349 |
| Minimum tail ESS | 4172.40606 |
| Mean acceptance rate | 0.45493 |
| Minimum sampled relative L1 (%) | 60.53702 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1.44206 | [1.39072, 1.47369] | 0.02877 |
| std | 0.20394 | [0.19668, 0.20841] | 0.02877 |
| p10 | 1.19202 | [1.14958, 1.21817] | 0.02877 |
| p25 | 1.29828 | [1.25206, 1.32676] | 0.02877 |
| p50 | 1.42781 | [1.37697, 1.45913] | 0.02877 |
| p75 | 1.5703 | [1.51439, 1.60475] | 0.02877 |
| p90 | 1.71041 | [1.64952, 1.74793] | 0.02877 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
