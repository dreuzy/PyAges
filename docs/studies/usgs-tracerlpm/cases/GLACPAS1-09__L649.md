:orphan:

# GLACPAS1-09__L649

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 28.90082 | 28.88501 | 29.11481 | 28.91702 | [28.79573, 29.10044] | 0.00527 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 9.04075 | 0.90408 | 8.80952 | 8.58578 | 8.57675 | 8.72205 | -0.51324 |
| 3He(trit) | 50.82328 | 10.16466 | 52.69656 | 50.97941 | 50.82328 | 53.27428 | 1.3981e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.33971 |
| Relative L1 at L1 optimum (%) | 5.13238 |
| Relative L1 at chi-square optimum (%) | 8.34774 |
| Published chi-square | 0.2535 |
| Chi-square at L1 optimum | 0.26341 |
| Chi-square at chi-square optimum | 0.18241 |
| L1 optimum distance from published point | 0.00015809 |
| Chi-square optimum distance from published point | 0.00214 |
| Distance between deterministic optima | 0.0023 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00393 |
| Minimum bulk ESS | 2641.06657 |
| Minimum tail ESS | 2995.9981 |
| Mean acceptance rate | 0.72743 |
| Minimum sampled relative L1 (%) | 5.13425 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 28.91702 | [28.79573, 29.10044] | 0.00527 |
| std | 7.15749 | [7.12747, 7.20289] | 0.00527 |
| p10 | 20.93082 | [20.84303, 21.06359] | 0.00527 |
| p25 | 22.92939 | [22.83322, 23.07483] | 0.00527 |
| p50 | 27.17946 | [27.06546, 27.35186] | 0.00527 |
| p75 | 33.63183 | [33.49076, 33.84515] | 0.00527 |
| p90 | 40.0842 | [39.91606, 40.33845] | 0.00527 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
