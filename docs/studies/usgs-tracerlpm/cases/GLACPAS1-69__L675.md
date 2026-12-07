:orphan:

# GLACPAS1-69__L675

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| mean_age | [0.01, 100] | 7.34865 | 5.8127 | 7.411 | 6.08084 | [4.36996, 8.20697] | 0.3155 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.61442 | 0.66144 | 6.91913 | 6.90893 | 7.19345 | 6.89961 | 0.8754 |
| SF6 | 7.30872 | 1.46174 | 6.35016 | 6.41579 | 6.77804 | 6.4016 | -0.36304 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 16.66977 |
| Relative L1 at L1 optimum (%) | 16.01488 |
| Relative L1 at chi-square optimum (%) | 16.72314 |
| Published chi-square | 0.5714 |
| Chi-square at L1 optimum | 0.89813 |
| Chi-square at chi-square optimum | 0.57102 |
| L1 optimum distance from published point | 0.01536 |
| Chi-square optimum distance from published point | 0.00062357 |
| Distance between deterministic optima | 0.01598 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.0054 |
| Minimum bulk ESS | 1504.4218 |
| Minimum tail ESS | 1957.54552 |
| Mean acceptance rate | 0.82667 |
| Minimum sampled relative L1 (%) | 16.01488 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6.08084 | [4.36996, 8.20697] | 0.3155 |
| std | 6.08084 | [4.36996, 8.20697] | 0.3155 |
| p10 | 0.64068 | [0.46042, 0.86469] | 0.3155 |
| p25 | 1.74935 | [1.25716, 2.361] | 0.3155 |
| p50 | 4.21492 | [3.02902, 5.68864] | 0.3155 |
| p75 | 8.42983 | [6.05805, 11.37728] | 0.3155 |
| p90 | 14.00164 | [10.0622, 18.89725] | 0.3155 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
