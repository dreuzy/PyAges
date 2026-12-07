:orphan:

# CMORPAS1-14__L746

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 4He |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 3.4318e+05] | 1.1439e+05 | 1.1438e+05 | 1.1438e+05 | 1.1441e+05 | [1.1114e+05, 1.1786e+05] | 0.02935 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 3.8176e-05 | 7.6351e-06 | 3.8182e-05 | 3.8181e-05 | 3.8176e-05 | 3.8176e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.01348 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 4.5447e-07 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 4.4937e-05 |
| Chi-square optimum distance from published point | 4.4937e-05 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01159 |
| Minimum bulk ESS | 1048.42734 |
| Minimum tail ESS | 960.41398 |
| Mean acceptance rate | 0.7448 |
| Minimum sampled relative L1 (%) | 0.00013829 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1.1441e+05 | [1.1114e+05, 1.1786e+05] | 0.02935 |
| std | 16180 | [15718, 16668] | 0.02935 |
| p10 | 94572 | [91873, 97425] | 0.02935 |
| p25 | 1.03e+05 | [1.0006e+05, 1.0611e+05] | 0.02935 |
| p50 | 1.1328e+05 | [1.1005e+05, 1.167e+05] | 0.02935 |
| p75 | 1.2458e+05 | [1.2103e+05, 1.2834e+05] | 0.02935 |
| p90 | 1.357e+05 | [1.3183e+05, 1.3979e+05] | 0.02935 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
