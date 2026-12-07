:orphan:

# CLOWPAS1-60__L322

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1170.75733] | 390.25244 | 389.45554 | 389.43668 | 389.50844 | [385.5923, 393.13309] | 0.00968 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.16301 | 0.00815 | 0.16312 | 0.16215 | 0.16301 | 0.16303 | -2.0252e-08 |
| SF6 | 0.19117 | 0.14603 | 0.00186 | 0.00194 | 0.00197 | 0.00197 | -1.29562 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 99.51472 |
| Relative L1 at L1 optimum (%) | 98.97107 |
| Relative L1 at chi-square optimum (%) | 98.98345 |
| Published chi-square | 1.6903 |
| Chi-square at L1 optimum | 1.67862 |
| Chi-square at chi-square optimum | 1.67861 |
| L1 optimum distance from published point | 0.00068068 |
| Chi-square optimum distance from published point | 0.00069679 |
| Distance between deterministic optima | 1.6109e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00833 |
| Minimum bulk ESS | 1106.70326 |
| Minimum tail ESS | 1178.03708 |
| Mean acceptance rate | 0.06077 |
| Minimum sampled relative L1 (%) | 98.9796 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 389.50844 | [385.5923, 393.13309] | 0.00968 |
| std | 204.20983 | [202.15669, 206.11014] | 0.00968 |
| p10 | 111.58364 | [110.46178, 112.62201] | 0.00968 |
| p25 | 211.52127 | [209.39463, 213.48963] | 0.00968 |
| p50 | 384.08821 | [380.22657, 387.66242] | 0.00968 |
| p75 | 564.77344 | [559.09517, 570.02905] | 0.00968 |
| p90 | 677.40995 | [670.59923, 683.71373] | 0.00968 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
