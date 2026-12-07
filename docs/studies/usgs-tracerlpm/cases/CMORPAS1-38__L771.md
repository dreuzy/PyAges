:orphan:

# CMORPAS1-38__L771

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
| mean_age | [0.01, 18585] | 6195.02946 | 6195.13582 | 6195.13582 | 6195.61737 | [5947.80745, 6454.47799] | 0.04089 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 51.10625 | 5.11063 | 51.10624 | 51.10685 | 51.10625 | 51.10625 | 1.5794e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00116 |
| Relative L1 at L1 optimum (%) | 1.5794e-11 |
| Relative L1 at chi-square optimum (%) | 1.6684e-13 |
| Published chi-square | 1.3527e-08 |
| Chi-square at L1 optimum | 2.4945e-24 |
| Chi-square at chi-square optimum | 2.7835e-28 |
| L1 optimum distance from published point | 5.7233e-06 |
| Chi-square optimum distance from published point | 5.7233e-06 |
| Distance between deterministic optima | 9.1169e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00149 |
| Minimum bulk ESS | 1315.46742 |
| Minimum tail ESS | 1417.45043 |
| Mean acceptance rate | 0.7293 |
| Minimum sampled relative L1 (%) | 0.00024239 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6195.61737 | [5947.80745, 6454.47799] | 0.04089 |
| std | 876.19261 | [841.147, 912.80103] | 0.04089 |
| p10 | 5121.35189 | [4916.51003, 5335.32835] | 0.04089 |
| p25 | 5577.88275 | [5354.78075, 5810.93365] | 0.04089 |
| p50 | 6134.37349 | [5889.01319, 6390.67526] | 0.04089 |
| p75 | 6746.58391 | [6476.73665, 7028.46459] | 0.04089 |
| p90 | 7348.55734 | [7054.63258, 7655.58923] | 0.04089 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
