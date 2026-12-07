:orphan:

# METXPAS1-29__L349

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | EMM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 424.21003] | 141.40334 | 117.48247 | 140.29086 | 134.74751 | [120.47554, 150.36475] | 0.11091 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.28527 | 0.12853 | 1.37714 | 1.36189 | 1.55228 | 1.36976 | 2.0775 |
| SF6 | 1.148 | 0.1722 | 0.95786 | 0.97103 | 1.148 | 0.97805 | -5.1718e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 21.3769 |
| Relative L1 at L1 optimum (%) | 20.77496 |
| Relative L1 at chi-square optimum (%) | 21.37848 |
| Published chi-square | 1.41155 |
| Chi-square at L1 optimum | 4.31599 |
| Chi-square at chi-square optimum | 1.40628 |
| L1 optimum distance from published point | 0.05639 |
| Chi-square optimum distance from published point | 0.00262 |
| Distance between deterministic optima | 0.05377 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00273 |
| Minimum bulk ESS | 1668.61264 |
| Minimum tail ESS | 3203.97318 |
| Mean acceptance rate | 0.83767 |
| Minimum sampled relative L1 (%) | 20.77496 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 134.74751 | [120.47554, 150.36475] | 0.11091 |
| std | 134.74751 | [120.47554, 150.36475] | 0.11091 |
| p10 | 14.19707 | [12.69336, 15.84251] | 0.11091 |
| p25 | 38.76444 | [34.65865, 43.25724] | 0.11091 |
| p50 | 93.39986 | [83.50728, 104.2249] | 0.11091 |
| p75 | 186.79972 | [167.01456, 208.4498] | 0.11091 |
| p90 | 310.26762 | [277.40517, 346.22762] | 0.11091 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
