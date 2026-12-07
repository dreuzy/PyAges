:orphan:

# PDBRPAS1-14__L600

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.44587 | 10.87564 | 11.97204 | 34.03779 | [12.48955, 49.39013] | 0.54205 |
| model_parameter_1 | [1e-06, 10] | 0.49294 | 0.48293 | 0.55333 | 6.17504 | [0.74335, 9.16885] | 0.68222 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.3605 | 0.43605 | 4.36633 | 4.33804 | 4.3605 | 4.36377 | 2.303e-08 |
| SF6 | 5.7434 | 1.31135 | 5.56614 | 5.63836 | 5.7434 | 5.5777 | -2.0522e-13 |
| 14C | 123.75924 | 24.75185 | 106.04081 | 105.84226 | 105.49089 | 106.07344 | -0.73806 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 16.82126 |
| Relative L1 at L1 optimum (%) | 14.76121 |
| Relative L1 at chi-square optimum (%) | 17.25054 |
| Published chi-square | 0.53305 |
| Chi-square at L1 optimum | 0.54473 |
| Chi-square at chi-square optimum | 0.52657 |
| L1 optimum distance from published point | 0.00409 |
| Chi-square optimum distance from published point | 0.00566 |
| Distance between deterministic optima | 0.00921 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.04749 |
| Minimum bulk ESS | 193.75439 |
| Minimum tail ESS | 568.22273 |
| Mean acceptance rate | 0.7071 |
| Minimum sampled relative L1 (%) | 14.85353 |
| Maximum absolute parameter correlation | 0.9386 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 34.03779 | [12.48955, 49.39013] | 0.54205 |
| std | 120.57154 | [14.94775, 207.52977] | 0.79862 |
| p10 | 1.06216 | [0.84745, 2.25417] | 0.6622 |
| p25 | 2.09127 | [1.68487, 3.75827] | 0.49573 |
| p50 | 5.512 | [4.53443, 7.20849] | 0.24257 |
| p75 | 17.53793 | [14.38443, 21.75874] | 0.21024 |
| p90 | 66.03119 | [28.35572, 86.50373] | 0.44031 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
