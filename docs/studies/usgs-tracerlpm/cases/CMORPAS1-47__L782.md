:orphan:

# CMORPAS1-47__L782

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 51731] | 17244 | 17185 | 17242 | 17366 | [17095, 17784] | 0.01983 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 17.2895 | 1.72895 | 17.19679 | 17.19632 | 17.2895 | 17.19846 | -5.2398e-13 |
| 4He | 3.3785e-06 | 6.757e-07 | 3.2629e-06 | 3.2625e-06 | 3.2514e-06 | 3.2622e-06 | -0.18816 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.97296 |
| Relative L1 at L1 optimum (%) | 3.76323 |
| Relative L1 at chi-square optimum (%) | 3.96817 |
| Published chi-square | 0.03239 |
| Chi-square at L1 optimum | 0.0354 |
| Chi-square at chi-square optimum | 0.03238 |
| L1 optimum distance from published point | 0.00114 |
| Chi-square optimum distance from published point | 2.6095e-05 |
| Distance between deterministic optima | 0.00111 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00413 |
| Minimum bulk ESS | 1193.97366 |
| Minimum tail ESS | 1491.57881 |
| Mean acceptance rate | 0.79933 |
| Minimum sampled relative L1 (%) | 3.76384 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17366 | [17095, 17784] | 0.01983 |
| std | 2455.98334 | [2417.57666, 2514.98516] | 0.01983 |
| p10 | 14355 | [14131, 14700] | 0.01983 |
| p25 | 15635 | [15390, 16011] | 0.01983 |
| p50 | 17195 | [16926, 17608] | 0.01983 |
| p75 | 18911 | [18615, 19365] | 0.01983 |
| p90 | 20598 | [20276, 21093] | 0.01983 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
