:orphan:

# CMORPAS1-08__L740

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
| mean_age | [0.01, 63390] | 21130 | 21130 | 21130 | 21136 | [20880, 21427] | 0.01293 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 11.81922 | 1.18192 | 11.81921 | 11.81981 | 11.81922 | 11.81922 | -7.5147e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00499 |
| Relative L1 at L1 optimum (%) | 7.5147e-14 |
| Relative L1 at chi-square optimum (%) | 1.0521e-13 |
| Published chi-square | 2.4933e-07 |
| Chi-square at L1 optimum | 5.6471e-29 |
| Chi-square at chi-square optimum | 1.1068e-28 |
| L1 optimum distance from published point | 7.848e-06 |
| Chi-square optimum distance from published point | 7.848e-06 |
| Distance between deterministic optima | 9.1825e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00277 |
| Minimum bulk ESS | 1227.76656 |
| Minimum tail ESS | 1205.40378 |
| Mean acceptance rate | 0.7345 |
| Minimum sampled relative L1 (%) | 0.00024508 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21136 | [20880, 21427] | 0.01293 |
| std | 2989.03787 | [2952.88444, 3030.17706] | 0.01293 |
| p10 | 17471 | [17260, 17711] | 0.01293 |
| p25 | 19028 | [18798, 19290] | 0.01293 |
| p50 | 20927 | [20674, 21215] | 0.01293 |
| p75 | 23015 | [22737, 23332] | 0.01293 |
| p90 | 25069 | [24766, 25414] | 0.01293 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
