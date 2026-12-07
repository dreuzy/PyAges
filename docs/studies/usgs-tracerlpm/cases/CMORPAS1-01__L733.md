:orphan:

# CMORPAS1-01__L733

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
| mean_age | [0.01, 2.2223e+06] | 7.4076e+05 | 7.3615e+05 | 7.3615e+05 | 7.3651e+05 | [7.1643e+05, 7.5757e+05] | 0.02792 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 0.00026696 | 5.3392e-05 | 0.00026864 | 0.00026864 | 0.00026696 | 0.00026696 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.62697 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 0.00098274 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00208 |
| Chi-square optimum distance from published point | 0.00208 |
| Distance between deterministic optima | 5.2385e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00241 |
| Minimum bulk ESS | 1190.7642 |
| Minimum tail ESS | 1516.38601 |
| Mean acceptance rate | 0.73857 |
| Minimum sampled relative L1 (%) | 6.2546e-05 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7.3651e+05 | [7.1643e+05, 7.5757e+05] | 0.02792 |
| std | 1.0416e+05 | [1.0132e+05, 1.0714e+05] | 0.02792 |
| p10 | 6.088e+05 | [5.9221e+05, 6.2621e+05] | 0.02792 |
| p25 | 6.6307e+05 | [6.45e+05, 6.8203e+05] | 0.02792 |
| p50 | 7.2923e+05 | [7.0935e+05, 7.5008e+05] | 0.02792 |
| p75 | 8.02e+05 | [7.8015e+05, 8.2494e+05] | 0.02792 |
| p90 | 8.7356e+05 | [8.4976e+05, 8.9854e+05] | 0.02792 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
