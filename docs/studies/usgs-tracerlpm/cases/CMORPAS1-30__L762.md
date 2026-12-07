:orphan:

# CMORPAS1-30__L762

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
| mean_age | [0.01, 92477] | 30826 | 30828 | 30828 | 30828 | [30583, 31066] | 0.00783 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 4.11903 | 0.4119 | 4.11903 | 4.11995 | 4.11903 | 4.11903 | 1.725e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.02238 |
| Relative L1 at L1 optimum (%) | 1.725e-13 |
| Relative L1 at chi-square optimum (%) | 4.3126e-14 |
| Published chi-square | 5.009e-06 |
| Chi-square at L1 optimum | 2.9757e-28 |
| Chi-square at chi-square optimum | 1.8598e-29 |
| L1 optimum distance from published point | 2.0955e-05 |
| Chi-square optimum distance from published point | 2.0955e-05 |
| Distance between deterministic optima | 5.1141e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00979 |
| Minimum bulk ESS | 1316.96449 |
| Minimum tail ESS | 1677.0706 |
| Mean acceptance rate | 0.08267 |
| Minimum sampled relative L1 (%) | 0.00149 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 30828 | [30583, 31066] | 0.00783 |
| std | 4359.7496 | [4325.11005, 4393.42722] | 0.00783 |
| p10 | 25483 | [25280, 25680] | 0.00783 |
| p25 | 27754 | [27534, 27969] | 0.00783 |
| p50 | 30523 | [30281, 30759] | 0.00783 |
| p75 | 33570 | [33303, 33829] | 0.00783 |
| p90 | 36565 | [36274, 36847] | 0.00783 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
