:orphan:

# BNRFPAS1-59__L969

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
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
| mean_age | [0.01, 51095] | 17032 | 16615 | 17030 | 16877 | [16549, 17563] | 0.03004 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 13.66013 | 0.68301 | 13.15281 | 13.15122 | 13.66013 | 13.15255 | -3.225e-13 |
| 4He | 8.4758e-07 | 4.2379e-08 | 7.9749e-07 | 7.9737e-07 | 7.7788e-07 | 7.9732e-07 | -1.64477 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 9.64943 |
| Relative L1 at L1 optimum (%) | 8.22383 |
| Relative L1 at chi-square optimum (%) | 9.6458 |
| Published chi-square | 1.95889 |
| Chi-square at L1 optimum | 2.70525 |
| Chi-square at chi-square optimum | 1.95889 |
| L1 optimum distance from published point | 0.00815 |
| Chi-square optimum distance from published point | 2.161e-05 |
| Distance between deterministic optima | 0.00813 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.003 |
| Minimum bulk ESS | 1327.72603 |
| Minimum tail ESS | 1706.22762 |
| Mean acceptance rate | 0.74853 |
| Minimum sampled relative L1 (%) | 8.22441 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16877 | [16549, 17563] | 0.03004 |
| std | 2386.83279 | [2340.41059, 2483.79448] | 0.03004 |
| p10 | 13951 | [13680, 14518] | 0.03004 |
| p25 | 15195 | [14899, 15812] | 0.03004 |
| p50 | 16711 | [16386, 17389] | 0.03004 |
| p75 | 18378 | [18021, 19125] | 0.03004 |
| p90 | 20018 | [19629, 20831] | 0.03004 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
