:orphan:

# PDBRPAS1-31__L611

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 14.71912 | 14.65023 | 14.69158 | 14.65976 | [14.19898, 15.07171] | 0.02977 |
| model_parameter_1 | [1e-06, 10] | 0.03427 | 0.04245 | 0.04247 | 0.0418 | [0.02257, 0.06039] | 0.45225 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.79937 | 0.37994 | 3.79592 | 3.76765 | 3.799 | 3.79534 | -0.00097733 |
| 3He(trit) | 4.94 | 0.988 | 4.95815 | 4.91438 | 4.94 | 4.95756 | -1.1553e-08 |
| 14C | 115.51766 | 23.10353 | 107.91986 | 107.7426 | 107.7194 | 107.7481 | -0.33754 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 8.08424 |
| Relative L1 at L1 optimum (%) | 6.76049 |
| Relative L1 at chi-square optimum (%) | 7.18729 |
| Published chi-square | 0.1209 |
| Chi-square at L1 optimum | 0.11393 |
| Chi-square at chi-square optimum | 0.11352 |
| L1 optimum distance from published point | 0.00075651 |
| Chi-square optimum distance from published point | 0.00061182 |
| Distance between deterministic optima | 0.00029242 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00695 |
| Minimum bulk ESS | 1737.00977 |
| Minimum tail ESS | 1841.59994 |
| Mean acceptance rate | 0.06167 |
| Minimum sampled relative L1 (%) | 6.7904 |
| Maximum absolute parameter correlation | 0.66592 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14.65976 | [14.19898, 15.07171] | 0.02977 |
| std | 4.23396 | [3.16067, 5.02875] | 0.22061 |
| p10 | 9.78209 | [8.79103, 11.11291] | 0.11868 |
| p25 | 11.61196 | [10.75894, 12.66522] | 0.08208 |
| p50 | 14.07582 | [13.4725, 14.67057] | 0.04256 |
| p75 | 16.99779 | [16.52639, 17.38611] | 0.02529 |
| p90 | 20.2444 | [18.96623, 21.08001] | 0.05221 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
