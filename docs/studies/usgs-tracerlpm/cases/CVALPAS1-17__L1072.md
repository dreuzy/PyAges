:orphan:

# CVALPAS1-17__L1072

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CVALPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 113.91917] | 37.97306 | 37.97311 | 37.98131 | 38.72754 | [37.59943, 43.24259] | 0.07286 |
| model_parameter_1 | [1e-06, 10] | 0.00661 | 0.00661 | 0.00663 | 0.00872 | [0.00565, 0.02582] | 1.15714 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.01567 | 0.05016 | 5.01562 | 5.01603 | 5.01567 | 5.01569 | -9.6795e-05 |
| 3He(trit) | 27.23 | 0.72 | 27.23 | 27.24026 | 27.23882 | 27.23024 | 0.01225 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.04478 |
| Relative L1 at L1 optimum (%) | 0.03249 |
| Relative L1 at chi-square optimum (%) | 0.00123 |
| Published chi-square | 0.00025352 |
| Chi-square at L1 optimum | 0.00015009 |
| Chi-square at chi-square optimum | 2.4253e-07 |
| L1 optimum distance from published point | 3.0985e-07 |
| Chi-square optimum distance from published point | 5.1243e-05 |
| Distance between deterministic optima | 5.0936e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 20000 |
| Retained draws represented here | 96006 |
| Maximum R-hat | 1.03964 |
| Minimum bulk ESS | 115.23062 |
| Minimum tail ESS | 415.35003 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.05179 |
| Maximum absolute parameter correlation | 0.8784 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 38.72754 | [37.59943, 43.24259] | 0.07286 |
| std | 5.1105 | [3.99461, 9.82397] | 0.57033 |
| p10 | 32.44959 | [31.6515, 32.64608] | 0.01533 |
| p25 | 35.12072 | [34.79315, 36.07412] | 0.01824 |
| p50 | 38.39082 | [37.38742, 42.15426] | 0.06208 |
| p75 | 41.95252 | [40.15554, 49.08853] | 0.10647 |
| p90 | 45.4516 | [42.81, 56.25664] | 0.14792 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
