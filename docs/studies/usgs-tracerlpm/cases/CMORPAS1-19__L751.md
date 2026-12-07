:orphan:

# CMORPAS1-19__L751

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
| mean_age | [0.01, 1.1374e+05] | 37912 | 37892 | 37892 | 37897 | [37663, 38153] | 0.00646 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.82328 | 0.18233 | 1.82328 | 1.81908 | 1.82328 | 1.82328 | 1.096e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.23072 |
| Relative L1 at L1 optimum (%) | 1.096e-13 |
| Relative L1 at chi-square optimum (%) | 9.7426e-14 |
| Published chi-square | 0.00053231 |
| Chi-square at L1 optimum | 1.2013e-28 |
| Chi-square at chi-square optimum | 9.4919e-29 |
| L1 optimum distance from published point | 0.00017594 |
| Chi-square optimum distance from published point | 0.00017594 |
| Distance between deterministic optima | 1.4714e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00199 |
| Minimum bulk ESS | 1281.6804 |
| Minimum tail ESS | 1218.26288 |
| Mean acceptance rate | 0.0744 |
| Minimum sampled relative L1 (%) | 0.00388 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 37897 | [37663, 38153] | 0.00646 |
| std | 5359.39861 | [5326.40441, 5395.69761] | 0.00646 |
| p10 | 31326 | [31133, 31538] | 0.00646 |
| p25 | 34118 | [33908, 34349] | 0.00646 |
| p50 | 37522 | [37291, 37776] | 0.00646 |
| p75 | 41267 | [41013, 41546] | 0.00646 |
| p90 | 44949 | [44672, 45253] | 0.00646 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
