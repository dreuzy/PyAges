:orphan:

# COPLPAS1-58__L854

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | COPLPAS1 |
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
| mean_age | [0.01, 1.0859e+05] | 36195 | 36081 | 36188 | 36127 | [35923, 36434] | 0.00707 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 2.24581 | 0.22458 | 2.21848 | 2.21659 | 2.24581 | 2.21837 | -2.5706e-14 |
| 4He | 7.4053e-07 | 3.7027e-08 | 7.313e-07 | 7.3125e-07 | 7.2895e-07 | 7.3111e-07 | -0.31268 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.55368 |
| Relative L1 at L1 optimum (%) | 1.56338 |
| Relative L1 at chi-square optimum (%) | 2.49351 |
| Published chi-square | 0.0797 |
| Chi-square at L1 optimum | 0.09777 |
| Chi-square at chi-square optimum | 0.07962 |
| L1 optimum distance from published point | 0.00105 |
| Chi-square optimum distance from published point | 6.4231e-05 |
| Distance between deterministic optima | 0.00098443 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00436 |
| Minimum bulk ESS | 1112.82248 |
| Minimum tail ESS | 1079.00464 |
| Mean acceptance rate | 0.75237 |
| Minimum sampled relative L1 (%) | 1.56353 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 36127 | [35923, 36434] | 0.00707 |
| std | 5109.17014 | [5080.22397, 5152.5162] | 0.00707 |
| p10 | 29863 | [29694, 30116] | 0.00707 |
| p25 | 32525 | [32341, 32801] | 0.00707 |
| p50 | 35770 | [35568, 36074] | 0.00707 |
| p75 | 39340 | [39117, 39674] | 0.00707 |
| p90 | 42850 | [42607, 43214] | 0.00707 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
