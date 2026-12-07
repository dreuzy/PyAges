:orphan:

# COPLPAS1-32__L801

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | COPLPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 180.16586] | 60.05529 | 60.05538 | 60.05599 | 148.21576 | [105.67058, 173.50693] | 0.22884 |
| model_parameter_1 | [1e-06, 10] | 0.00785 | 0.00785 | 0.00785 | 0.39287 | [0.15482, 0.55569] | 0.51019 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.62696 | 0.03627 | 3.62686 | 3.62884 | 3.62696 | 3.62688 | -6.4222e-05 |
| 14C | 96.64524 | 9.66452 | 101.15173 | 101.22535 | 101.22317 | 101.22308 | 0.47368 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.79083 |
| Relative L1 at L1 optimum (%) | 4.7369 |
| Relative L1 at chi-square optimum (%) | 4.7388 |
| Published chi-square | 0.22727 |
| Chi-square at L1 optimum | 0.22438 |
| Chi-square at chi-square optimum | 0.22437 |
| L1 optimum distance from published point | 4.1434e-07 |
| Chi-square optimum distance from published point | 2.7578e-06 |
| Distance between deterministic optima | 2.397e-06 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4000 |
| Retained draws represented here | 19206 |
| Maximum R-hat | 1.02618 |
| Minimum bulk ESS | 178.83798 |
| Minimum tail ESS | 165.4691 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 6.16537 |
| Maximum absolute parameter correlation | 0.65819 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 148.21576 | [105.67058, 173.50693] | 0.22884 |
| std | 131.36996 | [58.71992, 182.88869] | 0.47259 |
| p10 | 41.00393 | [37.98037, 46.34145] | 0.10195 |
| p25 | 63.38448 | [61.39532, 64.86791] | 0.02739 |
| p50 | 107.54516 | [91.75714, 113.3799] | 0.10053 |
| p75 | 186.42548 | [131.76889, 214.24037] | 0.22119 |
| p90 | 304.45275 | [181.75417, 378.16366] | 0.32256 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
