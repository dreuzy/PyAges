:orphan:

# CMORPAS1-28__L760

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
| mean_age | [0.01, 5.1165e+05] | 1.7055e+05 | 1.7052e+05 | 1.7052e+05 | 1.7039e+05 | [1.6555e+05, 1.7482e+05] | 0.02719 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 3.2261e-05 | 6.4523e-06 | 3.2268e-05 | 3.2268e-05 | 3.2261e-05 | 3.2261e-05 | 1.0502e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.02038 |
| Relative L1 at L1 optimum (%) | 2.1004e-14 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 1.0381e-06 |
| Chi-square at L1 optimum | 1.103e-30 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 6.7912e-05 |
| Chi-square optimum distance from published point | 6.7912e-05 |
| Distance between deterministic optima | 5.6882e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00594 |
| Minimum bulk ESS | 1114.52459 |
| Minimum tail ESS | 1093.02895 |
| Mean acceptance rate | 0.7308 |
| Minimum sampled relative L1 (%) | 2.2102e-06 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1.7039e+05 | [1.6555e+05, 1.7482e+05] | 0.02719 |
| std | 24097 | [23413, 24723] | 0.02719 |
| p10 | 1.4085e+05 | [1.3685e+05, 1.4451e+05] | 0.02719 |
| p25 | 1.534e+05 | [1.4905e+05, 1.5739e+05] | 0.02719 |
| p50 | 1.6871e+05 | [1.6392e+05, 1.7309e+05] | 0.02719 |
| p75 | 1.8554e+05 | [1.8028e+05, 1.9037e+05] | 0.02719 |
| p90 | 2.021e+05 | [1.9636e+05, 2.0735e+05] | 0.02719 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
