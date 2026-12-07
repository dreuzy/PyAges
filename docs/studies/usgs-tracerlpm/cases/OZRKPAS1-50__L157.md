:orphan:

# OZRKPAS1-50__L157

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 30.24497 | 30.56589 | 30.56589 | 30.57125 | [30.01914, 31.08523] | 0.01744 |
| fraction_component_1 | [0, 1] | 0.16053 | 0.1605 | 0.1605 | 0.16036 | [0.15389, 0.16612] | 0.03815 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 0.28294 | 0.05659 | 0.28294 | 0.29122 | 0.28294 | 0.28294 | 3.8328e-07 |
| 14C | 27.36484 | 5.47297 | 27.36484 | 27.30548 | 27.36484 | 27.36484 | 4.0947e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.14508 |
| Relative L1 at L1 optimum (%) | 7.6738e-06 |
| Relative L1 at chi-square optimum (%) | 1.9561e-13 |
| Published chi-square | 0.02155 |
| Chi-square at L1 optimum | 1.469e-13 |
| Chi-square at chi-square optimum | 4.9814e-29 |
| L1 optimum distance from published point | 0.00227 |
| Chi-square optimum distance from published point | 0.00227 |
| Distance between deterministic optima | 5.4478e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.03789 |
| Minimum bulk ESS | 211.77194 |
| Minimum tail ESS | 286.63121 |
| Mean acceptance rate | 0.07947 |
| Minimum sampled relative L1 (%) | 0.15531 |
| Maximum absolute parameter correlation | 0.7658 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 19317 | [19184, 19465] | 0.00727 |
| std | 8939.77643 | [8811.84846, 9050.05373] | 0.01332 |
| p10 | 31.64988 | [31.29001, 32.00466] | 0.01129 |
| p25 | 19113 | [19021, 19210] | 0.00496 |
| p50 | 22009 | [21976, 22046] | 0.00158 |
| p75 | 24543 | [24523, 24566] | 0.00088229 |
| p90 | 26891 | [26876, 26909] | 0.00061312 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
