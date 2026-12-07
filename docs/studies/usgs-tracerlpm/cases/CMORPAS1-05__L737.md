:orphan:

# CMORPAS1-05__L737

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
| mean_age | [0.01, 87969] | 29323 | 29325 | 29325 | 29330 | [29092, 29572] | 0.0082 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 4.89618 | 0.48962 | 4.89618 | 4.89721 | 4.89618 | 4.89618 | 9.0701e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.02105 |
| Relative L1 at L1 optimum (%) | 9.0701e-14 |
| Relative L1 at chi-square optimum (%) | 3.628e-14 |
| Published chi-square | 4.4301e-06 |
| Chi-square at L1 optimum | 8.2267e-29 |
| Chi-square at chi-square optimum | 1.3163e-29 |
| L1 optimum distance from published point | 2.0912e-05 |
| Chi-square optimum distance from published point | 2.0912e-05 |
| Distance between deterministic optima | 8.6846e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00493 |
| Minimum bulk ESS | 1017.4016 |
| Minimum tail ESS | 942.27309 |
| Mean acceptance rate | 0.7447 |
| Minimum sampled relative L1 (%) | 0.0005081 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 29330 | [29092, 29572] | 0.0082 |
| std | 4147.85554 | [4114.17325, 4182.16787] | 0.0082 |
| p10 | 24244 | [24047, 24445] | 0.0082 |
| p25 | 26405 | [26191, 26624] | 0.0082 |
| p50 | 29040 | [28804, 29280] | 0.0082 |
| p75 | 31938 | [31679, 32202] | 0.0082 |
| p90 | 34788 | [34505, 35076] | 0.0082 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
