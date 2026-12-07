:orphan:

# HPAQPAS1-30__L1210

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 353.45254] | 117.81751 | 117.81624 | 118.77829 | 204.23106 | [124.01487, 314.79809] | 0.46708 |
| fraction_component_1 | [0, 1] | 0.00379 | 0.00379 | 0.00382 | 0.00443 | [0.00395, 0.00457] | 0.07027 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.11599 | 0.0058 | 0.11599 | 0.116 | 0.11599 | 0.11599 | -3.8029e-09 |
| SF6 | 0.66939 | 7.4353 | 0.00035688 | 0.00036937 | 0.00036931 | 0.00037247 | -0.08998 |
| 14C | 69.81384 | 6.98138 | 68.7106 | 68.70594 | 68.70593 | 68.70622 | -0.15869 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 101.54394 |
| Relative L1 at L1 optimum (%) | 101.53178 |
| Relative L1 at chi-square optimum (%) | 101.53142 |
| Published chi-square | 0.03329 |
| Chi-square at L1 optimum | 0.03328 |
| Chi-square at chi-square optimum | 0.03327 |
| L1 optimum distance from published point | 2.5846e-06 |
| Chi-square optimum distance from published point | 0.00192 |
| Distance between deterministic optima | 0.00192 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0053 |
| Minimum bulk ESS | 884.81215 |
| Minimum tail ESS | 796.85521 |
| Mean acceptance rate | 0.0488 |
| Minimum sampled relative L1 (%) | 101.55623 |
| Maximum absolute parameter correlation | 0.55824 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 203.56162 | [123.73788, 313.64403] | 0.46646 |
| std | 30.46698 | [18.03761, 47.65949] | 0.48613 |
| p10 | 168.26022 | [102.20658, 259.36433] | 0.46701 |
| p25 | 183.59006 | [111.49739, 282.98787] | 0.46705 |
| p50 | 202.0501 | [122.69985, 311.43956] | 0.46706 |
| p75 | 222.28129 | [134.98196, 342.62257] | 0.46707 |
| p90 | 242.14847 | [147.04453, 373.24501] | 0.46707 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
