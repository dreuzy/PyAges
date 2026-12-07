:orphan:

# BISCPAS1-05__L5

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.09416 | 9.90107 | 10.11649 | 10.39594 | [9.87889, 10.93215] | 0.05066 |
| model_parameter_1 | [1e-06, 10] | 0.13966 | 0.1563 | 0.14337 | 0.11115 | [0.05439, 0.1584] | 0.46793 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.59875 | 0.15987 | 1.58354 | 1.57852 | 1.59875 | 1.5793 | 1.4635e-05 |
| 3He(trit) | 1.21 | 0.242 | 1.21784 | 1.20959 | 1.21 | 1.21954 | -1.1891e-09 |
| SF6 | 5.83743 | 1.16749 | 6.11893 | 6.19756 | 6.25373 | 6.19394 | 0.35658 |
| 14C | 74.39123 | 14.87825 | 72.6162 | 72.47781 | 72.40118 | 72.4917 | -0.13376 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 10.04055 |
| Relative L1 at L1 optimum (%) | 9.80694 |
| Relative L1 at chi-square optimum (%) | 10.66556 |
| Published chi-square | 0.1277 |
| Chi-square at L1 optimum | 0.14504 |
| Chi-square at chi-square optimum | 0.1259 |
| L1 optimum distance from published point | 0.0018 |
| Chi-square optimum distance from published point | 0.00030592 |
| Distance between deterministic optima | 0.00178 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.04041 |
| Minimum bulk ESS | 220.4825 |
| Minimum tail ESS | 290.12897 |
| Mean acceptance rate | 0.05633 |
| Minimum sampled relative L1 (%) | 9.96386 |
| Maximum absolute parameter correlation | 0.8195 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.39594 | [9.87889, 10.93215] | 0.05066 |
| std | 4.90626 | [3.55106, 5.62144] | 0.21099 |
| p10 | 5.25509 | [4.37822, 6.83833] | 0.23407 |
| p25 | 6.87931 | [5.96828, 8.30455] | 0.1698 |
| p50 | 9.36503 | [8.56643, 10.35081] | 0.09527 |
| p75 | 12.66236 | [12.23691, 13.08314] | 0.03341 |
| p90 | 16.79084 | [15.45034, 17.30249] | 0.05515 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
