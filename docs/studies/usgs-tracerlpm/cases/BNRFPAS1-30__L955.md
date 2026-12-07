:orphan:

# BNRFPAS1-30__L955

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
| mean_age | [0.01, 61144] | 20381 | 20743 | 20380 | 20583 | [20057, 20830] | 0.01877 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 9.21449 | 0.46072 | 9.55311 | 9.55239 | 9.21449 | 9.55325 | 3.8556e-15 |
| 4He | 1.2717e-07 | 6.3587e-09 | 1.3633e-07 | 1.3631e-07 | 1.3874e-07 | 1.3631e-07 | 1.81843 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 10.85414 |
| Relative L1 at L1 optimum (%) | 9.09213 |
| Relative L1 at chi-square optimum (%) | 10.8587 |
| Published chi-square | 2.60408 |
| Chi-square at L1 optimum | 3.30667 |
| Chi-square at chi-square optimum | 2.60407 |
| L1 optimum distance from published point | 0.00592 |
| Chi-square optimum distance from published point | 1.4856e-05 |
| Distance between deterministic optima | 0.00594 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00176 |
| Minimum bulk ESS | 912.94328 |
| Minimum tail ESS | 1052.60514 |
| Mean acceptance rate | 0.74607 |
| Minimum sampled relative L1 (%) | 9.09274 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20583 | [20057, 20830] | 0.01877 |
| std | 2910.89037 | [2836.51273, 2945.81413] | 0.01877 |
| p10 | 17014 | [16579, 17218] | 0.01877 |
| p25 | 18531 | [18057, 18753] | 0.01877 |
| p50 | 20380 | [19859, 20624] | 0.01877 |
| p75 | 22414 | [21841, 22682] | 0.01877 |
| p90 | 24413 | [23790, 24706] | 0.01877 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
