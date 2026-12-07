:orphan:

# CMORPAS1-33__L765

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
| mean_age | [0.01, 1.5013e+06] | 5.0043e+05 | 4.9838e+05 | 4.9838e+05 | 4.984e+05 | [4.8482e+05, 5.1244e+05] | 0.02771 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 9.4291e-05 | 1.8858e-05 | 9.468e-05 | 9.468e-05 | 9.4291e-05 | 9.4291e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.41204 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 0.00042444 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00137 |
| Chi-square optimum distance from published point | 0.00137 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00501 |
| Minimum bulk ESS | 1014.34078 |
| Minimum tail ESS | 927.31834 |
| Mean acceptance rate | 0.7406 |
| Minimum sampled relative L1 (%) | 4.0687e-06 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4.984e+05 | [4.8482e+05, 5.1244e+05] | 0.02771 |
| std | 70485 | [68564, 72470] | 0.02771 |
| p10 | 4.1198e+05 | [4.0075e+05, 4.2359e+05] | 0.02771 |
| p25 | 4.4871e+05 | [4.3648e+05, 4.6135e+05] | 0.02771 |
| p50 | 4.9347e+05 | [4.8003e+05, 5.0737e+05] | 0.02771 |
| p75 | 5.4272e+05 | [5.2793e+05, 5.5801e+05] | 0.02771 |
| p90 | 5.9115e+05 | [5.7504e+05, 6.078e+05] | 0.02771 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
