:orphan:

# VRPDPAS1-39__L255

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.26473 | 0.26377 | 0.26381 | 0.26489 | [0.25831, 0.27383] | 0.02929 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.52351 | 0.01524 | 1.52373 | 1.52907 | 1.52351 | 1.52375 | -5.5016e-07 |
| 14C | 41.43414 | 2.07171 | 40.60701 | 40.57471 | 40.54719 | 40.54836 | -0.42813 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.43896 |
| Relative L1 at L1 optimum (%) | 2.14064 |
| Relative L1 at chi-square optimum (%) | 2.15338 |
| Published chi-square | 0.30512 |
| Chi-square at L1 optimum | 0.18329 |
| Chi-square at chi-square optimum | 0.18305 |
| L1 optimum distance from published point | 0.00096205 |
| Chi-square optimum distance from published point | 0.00092097 |
| Distance between deterministic optima | 4.1072e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00619 |
| Minimum bulk ESS | 1008.40812 |
| Minimum tail ESS | 738.58217 |
| Mean acceptance rate | 0.74283 |
| Minimum sampled relative L1 (%) | 2.14153 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4044.67858 | [3995.58719, 4080.83868] | 0.01054 |
| std | 2514.42149 | [2496.31236, 2537.9756] | 0.00828 |
| p10 | 5.68491 | [5.65884, 5.70516] | 0.00407 |
| p25 | 7.42879 | [7.19477, 7.70714] | 0.03449 |
| p50 | 5097.6887 | [5080.80163, 5109.78728] | 0.00284 |
| p75 | 5771.68148 | [5762.41461, 5778.40078] | 0.00138 |
| p90 | 6357.50717 | [6350.67812, 6362.47234] | 0.00092758 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
