:orphan:

# GLACPAS1-40__L718

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| c2__mean_age | [0.01, 54673] | 18224 | 18185 | 18185 | 18186 | [17829, 18575] | 0.0205 |
| fraction_component_1 | [0, 1] | 0.03123 | 0.03066 | 0.03066 | 0.03063 | [0.02977, 0.03152] | 0.02863 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.25705 | 0.02571 | 0.25705 | 0.26187 | 0.25705 | 0.25705 | -1.0449e-06 |
| 14C | 18.4 | 1.84 | 18.4 | 18.39284 | 18.4 | 18.4 | 8.4025e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.91231 |
| Relative L1 at L1 optimum (%) | 1.0533e-05 |
| Relative L1 at chi-square optimum (%) | 2.3297e-13 |
| Published chi-square | 0.03511 |
| Chi-square at L1 optimum | 1.0919e-12 |
| Chi-square at chi-square optimum | 3.9266e-28 |
| L1 optimum distance from published point | 0.00065264 |
| Chi-square optimum distance from published point | 0.00065264 |
| Distance between deterministic optima | 3.4665e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00521 |
| Minimum bulk ESS | 1727.48239 |
| Minimum tail ESS | 1935.22037 |
| Mean acceptance rate | 0.00026667 |
| Minimum sampled relative L1 (%) | 0.08325 |
| Maximum absolute parameter correlation | 0.1361 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17627 | [17286, 18002] | 0.02031 |
| std | 4028.97333 | [3935.6154, 4129.6719] | 0.02408 |
| p10 | 14650 | [14367, 14962] | 0.02031 |
| p25 | 16197 | [15880, 16544] | 0.02051 |
| p50 | 17906 | [17555, 18289] | 0.0205 |
| p75 | 19734 | [19348, 20157] | 0.0205 |
| p90 | 21516 | [21094, 21977] | 0.0205 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
