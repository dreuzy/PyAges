:orphan:

# CVALPAS1-10__L1122

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CVALPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 228.44062] | 76.14687 | 76.14815 | 76.14815 | 76.1515 | [75.64964, 76.67251] | 0.00672 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.07129 | 0.00071286 | 0.07129 | 0.07129 | 0.07129 | 0.07129 | -1.9468e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.0066 |
| Relative L1 at L1 optimum (%) | 1.9468e-14 |
| Relative L1 at chi-square optimum (%) | 1.9468e-14 |
| Published chi-square | 4.356e-05 |
| Chi-square at L1 optimum | 3.79e-28 |
| Chi-square at chi-square optimum | 3.79e-28 |
| L1 optimum distance from published point | 5.5964e-06 |
| Chi-square optimum distance from published point | 5.5964e-06 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00121 |
| Minimum bulk ESS | 1512.04323 |
| Minimum tail ESS | 1682.7174 |
| Mean acceptance rate | 0.72107 |
| Minimum sampled relative L1 (%) | 0.00022545 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 76.1515 | [75.64964, 76.67251] | 0.00672 |
| std | 11.50819 | [11.43234, 11.58692] | 0.00672 |
| p10 | 61.69392 | [61.28733, 62.11601] | 0.00672 |
| p25 | 66.09391 | [65.65833, 66.5461] | 0.00672 |
| p50 | 74.63522 | [74.14336, 75.14585] | 0.00672 |
| p75 | 85.36315 | [84.80058, 85.94718] | 0.00672 |
| p90 | 93.41867 | [92.80302, 94.05781] | 0.00672 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
