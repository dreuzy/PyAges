:orphan:

# BNRFPAS1-23__L952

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
| mean_age | [0.01, 54012] | 18004 | 17820 | 18003 | 17996 | [17729, 18434] | 0.0196 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 12.22688 | 0.61134 | 12.01985 | 12.01852 | 12.22688 | 12.01968 | -1.9468e-13 |
| 4He | 2.48e-07 | 1.24e-08 | 2.4086e-07 | 2.4083e-07 | 2.3837e-07 | 2.4081e-07 | -0.77638 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.59507 |
| Relative L1 at L1 optimum (%) | 3.88191 |
| Relative L1 at chi-square optimum (%) | 4.59114 |
| Published chi-square | 0.45047 |
| Chi-square at L1 optimum | 0.60277 |
| Chi-square at chi-square optimum | 0.45046 |
| L1 optimum distance from published point | 0.0034 |
| Chi-square optimum distance from published point | 1.8996e-05 |
| Distance between deterministic optima | 0.00338 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01113 |
| Minimum bulk ESS | 945.60428 |
| Minimum tail ESS | 1439.02036 |
| Mean acceptance rate | 0.78513 |
| Minimum sampled relative L1 (%) | 3.88192 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17996 | [17729, 18434] | 0.0196 |
| std | 2545.08503 | [2507.25487, 2607.02231] | 0.0196 |
| p10 | 14876 | [14655, 15238] | 0.0196 |
| p25 | 16202 | [15961, 16596] | 0.0196 |
| p50 | 17819 | [17554, 18252] | 0.0196 |
| p75 | 19597 | [19306, 20074] | 0.0196 |
| p90 | 21345 | [21028, 21865] | 0.0196 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
