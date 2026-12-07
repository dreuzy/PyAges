:orphan:

# CMORPAS1-32__L764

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
| mean_age | [0.01, 1.0074e+06] | 3.358e+05 | 3.3566e+05 | 3.3566e+05 | 3.3575e+05 | [3.2647e+05, 3.4524e+05] | 0.02795 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 6.3507e-05 | 1.2701e-05 | 6.3533e-05 | 6.3533e-05 | 6.3507e-05 | 6.3507e-05 | -1.067e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.04116 |
| Relative L1 at L1 optimum (%) | 2.134e-14 |
| Relative L1 at chi-square optimum (%) | 2.134e-14 |
| Published chi-square | 4.236e-06 |
| Chi-square at L1 optimum | 1.1385e-30 |
| Chi-square at chi-square optimum | 1.1385e-30 |
| L1 optimum distance from published point | 0.00013715 |
| Chi-square optimum distance from published point | 0.00013715 |
| Distance between deterministic optima | 1.7334e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00353 |
| Minimum bulk ESS | 1183.19633 |
| Minimum tail ESS | 1543.00688 |
| Mean acceptance rate | 0.7258 |
| Minimum sampled relative L1 (%) | 0.00025835 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3.3575e+05 | [3.2647e+05, 3.4524e+05] | 0.02795 |
| std | 47482 | [46170, 48825] | 0.02795 |
| p10 | 2.7753e+05 | [2.6987e+05, 2.8538e+05] | 0.02795 |
| p25 | 3.0227e+05 | [2.9392e+05, 3.1082e+05] | 0.02795 |
| p50 | 3.3243e+05 | [3.2325e+05, 3.4183e+05] | 0.02795 |
| p75 | 3.6561e+05 | [3.5551e+05, 3.7595e+05] | 0.02795 |
| p90 | 3.9823e+05 | [3.8723e+05, 4.0949e+05] | 0.02795 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
