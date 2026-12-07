:orphan:

# SECPPASG-C-59__L502

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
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
| c2__mean_age | [0.01, 57434] | 19145 | 19140 | 19140 | 22839 | [22384, 23332] | 0.02075 |
| fraction_component_1 | [0, 1] | 0.0542 | 0.05383 | 0.05383 | 0.05379 | [0.05225, 0.05543] | 0.02963 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.34169 | 0.05125 | 0.34169 | 0.34407 | 0.34169 | 0.34169 | 1.408e-14 |
| 14C | 14.87348 | 1.18988 | 14.87348 | 14.87103 | 14.87348 | 14.87348 | 4.7772e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.71267 |
| Relative L1 at L1 optimum (%) | 5.9338e-13 |
| Relative L1 at chi-square optimum (%) | 2.7458e-06 |
| Published chi-square | 0.00216 |
| Chi-square at L1 optimum | 2.4804e-27 |
| Chi-square at chi-square optimum | 2.6102e-14 |
| L1 optimum distance from published point | 0.00027043 |
| Chi-square optimum distance from published point | 0.00027043 |
| Distance between deterministic optima | 1.0953e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01199 |
| Minimum bulk ESS | 1616.15128 |
| Minimum tail ESS | 1724.85631 |
| Mean acceptance rate | 0.00413 |
| Minimum sampled relative L1 (%) | 0.08737 |
| Maximum absolute parameter correlation | 0.34261 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21612 | [21195, 22067] | 0.02016 |
| std | 6034.28191 | [5875.78285, 6203.71298] | 0.02717 |
| p10 | 17913 | [17569, 18289] | 0.0201 |
| p25 | 20157 | [19761, 20586] | 0.02045 |
| p50 | 22386 | [21944, 22866] | 0.02059 |
| p75 | 24716 | [24226, 25247] | 0.02066 |
| p90 | 26968 | [26433, 27549] | 0.02069 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
