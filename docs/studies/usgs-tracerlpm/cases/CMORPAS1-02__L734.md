:orphan:

# CMORPAS1-02__L734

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
| mean_age | [0.01, 2.5871e+05] | 86237 | 86181 | 86181 | 86203 | [83709, 88447] | 0.02748 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 2.3496e-05 | 4.6992e-06 | 2.3512e-05 | 2.3511e-05 | 2.3496e-05 | 2.3496e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.06459 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 1.0429e-05 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00021516 |
| Chi-square optimum distance from published point | 0.00021516 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00447 |
| Minimum bulk ESS | 1160.52904 |
| Minimum tail ESS | 1260.80324 |
| Mean acceptance rate | 0.73027 |
| Minimum sampled relative L1 (%) | 0.00179 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 86203 | [83709, 88447] | 0.02748 |
| std | 12191 | [11838, 12508] | 0.02748 |
| p10 | 71256 | [69195, 73111] | 0.02748 |
| p25 | 77608 | [75363, 79628] | 0.02748 |
| p50 | 85351 | [82881, 87572] | 0.02748 |
| p75 | 93869 | [91153, 96312] | 0.02748 |
| p90 | 1.0224e+05 | [99286, 1.0491e+05] | 0.02748 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
