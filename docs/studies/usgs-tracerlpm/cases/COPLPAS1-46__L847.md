:orphan:

# COPLPAS1-46__L847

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
| mean_age | [0.01, 194.60167] | 64.86722 | 64.86726 | 64.86742 | 167.30112 | [123.02343, 188.77886] | 0.19652 |
| model_parameter_1 | [1e-06, 10] | 0.00727 | 0.00727 | 0.00727 | 0.53966 | [0.22522, 0.7376] | 0.47473 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.721 | 0.04721 | 4.72086 | 4.72212 | 4.721 | 4.72089 | -3.5807e-05 |
| 14C | 67.8986 | 6.78986 | 71.10382 | 71.16007 | 71.15931 | 71.15923 | 0.48023 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.82702 |
| Relative L1 at L1 optimum (%) | 4.80235 |
| Relative L1 at chi-square optimum (%) | 4.80456 |
| Published chi-square | 0.23129 |
| Chi-square at L1 optimum | 0.23062 |
| Chi-square at chi-square optimum | 0.23062 |
| L1 optimum distance from published point | 1.7508e-07 |
| Chi-square optimum distance from published point | 7.0546e-07 |
| Distance between deterministic optima | 5.5084e-07 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 6000 |
| Retained draws represented here | 28806 |
| Maximum R-hat | 1.01615 |
| Minimum bulk ESS | 422.0981 |
| Minimum tail ESS | 327.0276 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 7.21499 |
| Maximum absolute parameter correlation | 0.64527 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 167.30112 | [123.02343, 188.77886] | 0.19652 |
| std | 173.76589 | [82.56632, 229.21715] | 0.42198 |
| p10 | 37.75383 | [33.81822, 45.73714] | 0.15785 |
| p25 | 61.06744 | [56.83755, 66.00317] | 0.07505 |
| p50 | 109.0749 | [100.32369, 112.69789] | 0.05672 |
| p75 | 206.63999 | [155.12191, 226.14726] | 0.17186 |
| p90 | 363.19856 | [227.39834, 429.43649] | 0.27814 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
