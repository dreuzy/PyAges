:orphan:

# CMORPAS1-45__L780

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
| mean_age | [0.01, 1.9836e+06] | 6.6121e+05 | 6.6066e+05 | 6.6066e+05 | 6.6052e+05 | [6.4207e+05, 6.7873e+05] | 0.02775 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 0.00012499 | 2.4999e-05 | 0.0001251 | 0.0001251 | 0.00012499 | 0.00012499 | -4.337e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.08345 |
| Relative L1 at L1 optimum (%) | 8.674e-14 |
| Relative L1 at chi-square optimum (%) | 2.1685e-14 |
| Published chi-square | 1.7411e-05 |
| Chi-square at L1 optimum | 1.8809e-29 |
| Chi-square at chi-square optimum | 1.1756e-30 |
| L1 optimum distance from published point | 0.00027795 |
| Chi-square optimum distance from published point | 0.00027795 |
| Distance between deterministic optima | 1.7606e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00799 |
| Minimum bulk ESS | 1051.68547 |
| Minimum tail ESS | 1366.04588 |
| Mean acceptance rate | 0.73407 |
| Minimum sampled relative L1 (%) | 0.00037259 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6.6052e+05 | [6.4207e+05, 6.7873e+05] | 0.02775 |
| std | 93412 | [90802, 95987] | 0.02775 |
| p10 | 5.4599e+05 | [5.3074e+05, 5.6105e+05] | 0.02775 |
| p25 | 5.9467e+05 | [5.7805e+05, 6.1106e+05] | 0.02775 |
| p50 | 6.5399e+05 | [6.3572e+05, 6.7202e+05] | 0.02775 |
| p75 | 7.1926e+05 | [6.9917e+05, 7.3909e+05] | 0.02775 |
| p90 | 7.8344e+05 | [7.6155e+05, 8.0504e+05] | 0.02775 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
