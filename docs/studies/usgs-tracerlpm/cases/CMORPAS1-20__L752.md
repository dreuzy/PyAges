:orphan:

# CMORPAS1-20__L752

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
| mean_age | [0.01, 30424] | 10141 | 10141 | 10141 | 10153 | [9885.21313, 10475] | 0.02906 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 33.08316 | 3.30832 | 33.08313 | 33.08362 | 33.08316 | 33.08316 | 1.0739e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00139 |
| Relative L1 at L1 optimum (%) | 1.0739e-13 |
| Relative L1 at chi-square optimum (%) | 2.3625e-13 |
| Published chi-square | 1.9183e-08 |
| Chi-square at L1 optimum | 1.1532e-28 |
| Chi-square at chi-square optimum | 5.5815e-28 |
| L1 optimum distance from published point | 4.6783e-06 |
| Chi-square optimum distance from published point | 4.6783e-06 |
| Distance between deterministic optima | 4.6635e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00465 |
| Minimum bulk ESS | 868.42889 |
| Minimum tail ESS | 645.99462 |
| Mean acceptance rate | 0.7316 |
| Minimum sampled relative L1 (%) | 0.00037349 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10153 | [9885.21313, 10475] | 0.02906 |
| std | 1435.85614 | [1397.98025, 1481.44349] | 0.02906 |
| p10 | 8392.58911 | [8171.20424, 8659.04747] | 0.02906 |
| p25 | 9140.72672 | [8899.60702, 9430.93789] | 0.02906 |
| p50 | 10053 | [9787.49749, 10372] | 0.02906 |
| p75 | 11056 | [10764, 11407] | 0.02906 |
| p90 | 12042 | [11725, 12425] | 0.02906 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
