:orphan:

# GLACPAS1-83__L680

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.27568 | 8.18004 | 8.27425 | 7.92687 | [7.71514, 8.2667] | 0.03479 |
| model_parameter_1 | [1e-06, 10] | 0.001 | 1e-06 | 1e-06 | 0.02892 | [0.0068, 0.06815] | 1.06067 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.79937 | 0.47994 | 5.04462 | 4.99692 | 4.96482 | 4.94688 | 0.34472 |
| 3He(trit) | 2.84046 | 0.56809 | 2.99379 | 2.96276 | 2.90147 | 2.93271 | 0.10738 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 8.42139 |
| Relative L1 at L1 optimum (%) | 5.59486 |
| Relative L1 at chi-square optimum (%) | 6.32088 |
| Published chi-square | 0.21576 |
| Chi-square at L1 optimum | 0.13036 |
| Chi-square at chi-square optimum | 0.12083 |
| L1 optimum distance from published point | 0.00068002 |
| Chi-square optimum distance from published point | 7.1606e-05 |
| Distance between deterministic optima | 0.00066621 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00766 |
| Minimum bulk ESS | 832.63326 |
| Minimum tail ESS | 578.56639 |
| Mean acceptance rate | 0.2343 |
| Minimum sampled relative L1 (%) | 6.08578 |
| Maximum absolute parameter correlation | 0.12062 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7.92687 | [7.71514, 8.2667] | 0.03479 |
| std | 1.91877 | [0.93168, 2.9305] | 0.52086 |
| p10 | 5.76467 | [4.69143, 6.81839] | 0.18448 |
| p25 | 6.64772 | [5.80481, 7.32871] | 0.11462 |
| p50 | 7.72711 | [7.33614, 8.06157] | 0.04694 |
| p75 | 9.0898 | [8.41487, 9.63863] | 0.06732 |
| p90 | 10.5268 | [9.00549, 11.92531] | 0.13869 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
