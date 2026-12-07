:orphan:

# CMORPAS1-50__L785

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
| mean_age | [0.01, 99494] | 33165 | 33166 | 33166 | 33165 | [32930, 33408] | 0.00722 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 3.14281 | 0.31428 | 3.14281 | 3.1433 | 3.14281 | 3.14281 | -1.413e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.01538 |
| Relative L1 at L1 optimum (%) | 1.413e-14 |
| Relative L1 at chi-square optimum (%) | 6.7825e-13 |
| Published chi-square | 2.3651e-06 |
| Chi-square at L1 optimum | 1.9967e-30 |
| Chi-square at chi-square optimum | 4.6003e-27 |
| L1 optimum distance from published point | 1.3366e-05 |
| Chi-square optimum distance from published point | 1.3366e-05 |
| Distance between deterministic optima | 6.5817e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00161 |
| Minimum bulk ESS | 1143.82861 |
| Minimum tail ESS | 1336.31435 |
| Mean acceptance rate | 0.74567 |
| Minimum sampled relative L1 (%) | 0.00024598 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 33165 | [32930, 33408] | 0.00722 |
| std | 4690.29273 | [4656.9542, 4724.66991] | 0.00722 |
| p10 | 27415 | [27220, 27616] | 0.00722 |
| p25 | 29859 | [29646, 30077] | 0.00722 |
| p50 | 32838 | [32604, 33078] | 0.00722 |
| p75 | 36115 | [35858, 36379] | 0.00722 |
| p90 | 39337 | [39058, 39625] | 0.00722 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
