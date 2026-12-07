:orphan:

# CMORPAS1-44__L779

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
| mean_age | [0.01, 1.0745e+06] | 3.5817e+05 | 3.5714e+05 | 3.5714e+05 | 3.5704e+05 | [3.4727e+05, 3.6691e+05] | 0.0275 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 6.7571e-05 | 1.3514e-05 | 6.7766e-05 | 6.7766e-05 | 6.7571e-05 | 6.7571e-05 | -7.0199e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.2887 |
| Relative L1 at L1 optimum (%) | 1.404e-13 |
| Relative L1 at chi-square optimum (%) | 2.0057e-14 |
| Published chi-square | 0.00020837 |
| Chi-square at L1 optimum | 4.9279e-29 |
| Chi-square at chi-square optimum | 1.0057e-30 |
| L1 optimum distance from published point | 0.00095957 |
| Chi-square optimum distance from published point | 0.00095957 |
| Distance between deterministic optima | 4.8754e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00685 |
| Minimum bulk ESS | 1083.28133 |
| Minimum tail ESS | 1268.6591 |
| Mean acceptance rate | 0.73663 |
| Minimum sampled relative L1 (%) | 0.00083809 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3.5704e+05 | [3.4727e+05, 3.6691e+05] | 0.0275 |
| std | 50493 | [49112, 51889] | 0.0275 |
| p10 | 2.9513e+05 | [2.8706e+05, 3.0329e+05] | 0.0275 |
| p25 | 3.2144e+05 | [3.1265e+05, 3.3033e+05] | 0.0275 |
| p50 | 3.5351e+05 | [3.4384e+05, 3.6329e+05] | 0.0275 |
| p75 | 3.8879e+05 | [3.7816e+05, 3.9954e+05] | 0.0275 |
| p90 | 4.2348e+05 | [4.119e+05, 4.3519e+05] | 0.0275 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
