:orphan:

# CMORPAS1-07__L739

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 42318] | 14106 | 14106 | 14106 | 14102 | [13786, 14395] | 0.02159 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 22.86617 | 2.28662 | 22.86613 | 22.86569 | 22.86617 | 22.86617 | -2.6413e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00208 |
| Relative L1 at L1 optimum (%) | 2.6413e-13 |
| Relative L1 at chi-square optimum (%) | 5.5933e-13 |
| Published chi-square | 4.3241e-08 |
| Chi-square at L1 optimum | 6.9764e-28 |
| Chi-square at chi-square optimum | 3.1285e-27 |
| L1 optimum distance from published point | 5.3506e-06 |
| Chi-square optimum distance from published point | 5.3506e-06 |
| Distance between deterministic optima | 1.6334e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00198 |
| Minimum bulk ESS | 1215.06369 |
| Minimum tail ESS | 1061.45293 |
| Mean acceptance rate | 0.72377 |
| Minimum sampled relative L1 (%) | 0.000571 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14102 | [13786, 14395] | 0.02159 |
| std | 1994.29662 | [1949.67403, 2035.80558] | 0.02159 |
| p10 | 11657 | [11396, 11899] | 0.02159 |
| p25 | 12696 | [12412, 12960] | 0.02159 |
| p50 | 13962 | [13650, 14253] | 0.02159 |
| p75 | 15356 | [15012, 15675] | 0.02159 |
| p90 | 16726 | [16352, 17074] | 0.02159 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
