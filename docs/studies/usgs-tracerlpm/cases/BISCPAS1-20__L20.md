:orphan:

# BISCPAS1-20__L20

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.38146 | 8.49485 | 8.48731 | 14.99912 | [9.12144, 18.69345] | 0.31909 |
| model_parameter_1 | [1e-06, 11.03427] | 2.00685 | 2.12883 | 2.09398 | 7.9728 | [3.10078, 10.47292] | 0.46233 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.21944 | 0.22194 | 2.21672 | 2.21371 | 2.21944 | 2.21702 | -2.171e-06 |
| 3He(trit) | 2.72 | 0.544 | 2.71731 | 2.69163 | 2.72 | 2.72076 | -1.3378e-09 |
| 14C | 78.45697 | 15.69139 | 76.33765 | 76.21446 | 76.19217 | 76.2054 | -0.14433 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.15919 |
| Relative L1 at L1 optimum (%) | 2.88671 |
| Relative L1 at chi-square optimum (%) | 3.00663 |
| Published chi-square | 0.02381 |
| Chi-square at L1 optimum | 0.02083 |
| Chi-square at chi-square optimum | 0.02071 |
| L1 optimum distance from published point | 0.00786 |
| Chi-square optimum distance from published point | 0.00563 |
| Distance between deterministic optima | 0.00223 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.06974 |
| Minimum bulk ESS | 104.74248 |
| Minimum tail ESS | 318.5251 |
| Mean acceptance rate | 0.66703 |
| Minimum sampled relative L1 (%) | 3.12972 |
| Maximum absolute parameter correlation | 0.97021 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14.99912 | [9.12144, 18.69345] | 0.31909 |
| std | 59.80809 | [22.63204, 85.28191] | 0.52376 |
| p10 | 0.34205 | [0.31466, 0.49684] | 0.26631 |
| p25 | 0.68037 | [0.62873, 0.95144] | 0.23716 |
| p50 | 1.83921 | [1.71852, 2.36596] | 0.17601 |
| p75 | 6.73878 | [6.40673, 7.46765] | 0.07872 |
| p90 | 26.71325 | [21.25039, 29.92621] | 0.16239 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
