:orphan:

# METXPAS1-68__L384

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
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
| mean_age | [0.01, 1.6891e+05] | 56303 | 56300 | 56300 | 56351 | [54892, 57943] | 0.02707 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 5.8836e-06 | 7.6744e-08 | 5.8843e-06 | 5.884e-06 | 5.8836e-06 | 5.8836e-06 | -1.1037e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00649 |
| Relative L1 at L1 optimum (%) | 1.4396e-14 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 2.4756e-05 |
| Chi-square at L1 optimum | 1.2182e-28 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 2.1632e-05 |
| Chi-square optimum distance from published point | 2.1632e-05 |
| Distance between deterministic optima | 4.3076e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00668 |
| Minimum bulk ESS | 1007.21809 |
| Minimum tail ESS | 1128.9318 |
| Mean acceptance rate | 0.73593 |
| Minimum sampled relative L1 (%) | 0.00073681 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 56351 | [54892, 57943] | 0.02707 |
| std | 7969.28104 | [7762.96224, 8194.39896] | 0.02707 |
| p10 | 46581 | [45375, 47896] | 0.02707 |
| p25 | 50733 | [49419, 52166] | 0.02707 |
| p50 | 55794 | [54350, 57370] | 0.02707 |
| p75 | 61363 | [59774, 63096] | 0.02707 |
| p90 | 66838 | [65107, 68726] | 0.02707 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
