:orphan:

# VRPDPAS1-08__L207

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6+14C |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 7.45283 | 7.89368 | 7.75628 | 7.86224 | [7.28847, 8.4606] | 0.07454 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 5.9512 | 1.49284 | 5.98611 | 6.06445 | 5.9512 | 5.98604 | 4.0681e-10 |
| 14C | 75.609 | 3.78045 | 75.73151 | 75.59004 | 75.79534 | 75.73129 | 0.04929 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.92797 |
| Relative L1 at L1 optimum (%) | 0.24646 |
| Relative L1 at chi-square optimum (%) | 0.74718 |
| Published chi-square | 0.00578 |
| Chi-square at L1 optimum | 0.00243 |
| Chi-square at chi-square optimum | 0.00159 |
| L1 optimum distance from published point | 0.00441 |
| Chi-square optimum distance from published point | 0.00303 |
| Distance between deterministic optima | 0.00137 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00345 |
| Minimum bulk ESS | 3789.0548 |
| Minimum tail ESS | 4262.32573 |
| Mean acceptance rate | 0.38853 |
| Minimum sampled relative L1 (%) | 0.24953 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7.86224 | [7.28847, 8.4606] | 0.07454 |
| std | 1.11189 | [1.03075, 1.19651] | 0.07454 |
| p10 | 6.499 | [6.02472, 6.99361] | 0.07454 |
| p25 | 7.07834 | [6.56177, 7.61704] | 0.07454 |
| p50 | 7.78452 | [7.21643, 8.37697] | 0.07454 |
| p75 | 8.56142 | [7.93662, 9.21299] | 0.07454 |
| p90 | 9.32532 | [8.64478, 10.03503] | 0.07454 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
