:orphan:

# CMORPAS1-12__L744

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1.2038e+05] | 40126 | 40014 | 40059 | 40052 | [39849, 40347] | 0.00622 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.42417 | 0.14242 | 1.41632 | 1.40552 | 1.42417 | 1.4168 | 8.5595e-13 |
| 4He | 9.2357e-06 | 1.8471e-06 | 8.2427e-06 | 8.2422e-06 | 8.2192e-06 | 8.2283e-06 | -0.55031 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 12.06683 |
| Relative L1 at L1 optimum (%) | 11.00617 |
| Relative L1 at chi-square optimum (%) | 11.42578 |
| Published chi-square | 0.30645 |
| Chi-square at L1 optimum | 0.30284 |
| Chi-square at chi-square optimum | 0.30015 |
| L1 optimum distance from published point | 0.0009296 |
| Chi-square optimum distance from published point | 0.00056343 |
| Distance between deterministic optima | 0.00036617 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.0064 |
| Minimum bulk ESS | 886.94413 |
| Minimum tail ESS | 604.23281 |
| Mean acceptance rate | 0.72803 |
| Minimum sampled relative L1 (%) | 11.00677 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 40052 | [39849, 40347] | 0.00622 |
| std | 5664.18664 | [5635.44289, 5705.86196] | 0.00622 |
| p10 | 33107 | [32939, 33351] | 0.00622 |
| p25 | 36058 | [35875, 36324] | 0.00622 |
| p50 | 39656 | [39455, 39948] | 0.00622 |
| p75 | 43614 | [43392, 43934] | 0.00622 |
| p90 | 47505 | [47264, 47855] | 0.00622 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
