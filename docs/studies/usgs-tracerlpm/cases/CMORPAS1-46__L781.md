:orphan:

# CMORPAS1-46__L781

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
| mean_age | [0.01, 6.3064e+05] | 2.1021e+05 | 2.1016e+05 | 2.1016e+05 | 2.1024e+05 | [2.046e+05, 2.1624e+05] | 0.02767 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 3.9762e-05 | 7.9524e-06 | 3.9772e-05 | 3.9772e-05 | 3.9762e-05 | 3.9762e-05 | -2.5563e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.02531 |
| Relative L1 at L1 optimum (%) | 5.1126e-13 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 1.6012e-06 |
| Chi-square at L1 optimum | 6.5348e-28 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 8.4338e-05 |
| Chi-square optimum distance from published point | 8.4338e-05 |
| Distance between deterministic optima | 1.6614e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00442 |
| Minimum bulk ESS | 1032.98759 |
| Minimum tail ESS | 1179.31858 |
| Mean acceptance rate | 0.7394 |
| Minimum sampled relative L1 (%) | 7.065e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2.1024e+05 | [2.046e+05, 2.1624e+05] | 0.02767 |
| std | 29732 | [28935, 30581] | 0.02767 |
| p10 | 1.7378e+05 | [1.6913e+05, 1.7875e+05] | 0.02767 |
| p25 | 1.8928e+05 | [1.842e+05, 1.9468e+05] | 0.02767 |
| p50 | 2.0816e+05 | [2.0258e+05, 2.141e+05] | 0.02767 |
| p75 | 2.2893e+05 | [2.228e+05, 2.3547e+05] | 0.02767 |
| p90 | 2.4936e+05 | [2.4268e+05, 2.5648e+05] | 0.02767 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
