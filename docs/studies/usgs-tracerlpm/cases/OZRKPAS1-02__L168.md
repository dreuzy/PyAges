:orphan:

# OZRKPAS1-02__L168

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| c2__mean_age | [0.01, 74380] | 24793 | 24742 | 24742 | 24751 | [24324, 25166] | 0.017 |
| fraction_component_1 | [0, 1] | 0.03175 | 0.03137 | 0.03137 | 0.03137 | [0.03046, 0.03225] | 0.02846 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.11285 | 0.01129 | 0.11285 | 0.11424 | 0.11285 | 0.11285 | 5.9027e-14 |
| 14C | 11.08715 | 2.21743 | 11.08715 | 11.08073 | 11.08715 | 11.08715 | -8.812e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.28755 |
| Relative L1 at L1 optimum (%) | 7.6651e-13 |
| Relative L1 at chi-square optimum (%) | 3.2865e-13 |
| Published chi-square | 0.01513 |
| Chi-square at L1 optimum | 3.5618e-27 |
| Chi-square at chi-square optimum | 3.9223e-28 |
| L1 optimum distance from published point | 0.00055598 |
| Chi-square optimum distance from published point | 0.00055598 |
| Distance between deterministic optima | 4.2431e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00928 |
| Minimum bulk ESS | 1653.76464 |
| Minimum tail ESS | 1918.72076 |
| Mean acceptance rate | 0.00617 |
| Minimum sampled relative L1 (%) | 0.08032 |
| Maximum absolute parameter correlation | 0.26355 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23973 | [23570, 24368] | 0.01664 |
| std | 5520.43571 | [5395.5847, 5636.05501] | 0.02178 |
| p10 | 19926 | [19590, 20254] | 0.01665 |
| p25 | 22037 | [21660, 22405] | 0.01691 |
| p50 | 24366 | [23946, 24772] | 0.01695 |
| p75 | 26856 | [26392, 27306] | 0.01703 |
| p90 | 29281 | [28775, 29773] | 0.01704 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
