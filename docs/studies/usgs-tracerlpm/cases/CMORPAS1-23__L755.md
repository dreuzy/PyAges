:orphan:

# CMORPAS1-23__L755

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.13782 | 0.13318 | 0.14315 | — | — | — |
| c1__mean_age | [0.01, 100] | 14.30528 | 12.8052 | 14.85258 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.79624 | 0.07962 | 0.80003 | 0.80003 | 0.79624 | 0.82877 | 1.2565e-06 |
| 3He(trit) | 11.61 | 0.58 | 11.02453 | 11.02326 | 10.91845 | 11.05828 | -1.19233 |
| SF6 | 1.05165 | 0.25038 | 0.63277 | 0.63276 | 0.65636 | 0.63961 | -1.57874 |
| 14C | 92.09497 | 9.2095 | 69.4963 | 69.48916 | 69.25753 | 69.67001 | -2.47977 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 69.90719 |
| Relative L1 at L1 optimum (%) | 68.34209 |
| Relative L1 at chi-square optimum (%) | 72.367 |
| Published chi-square | 9.84962 |
| Chi-square at L1 optimum | 10.06335 |
| Chi-square at chi-square optimum | 9.70893 |
| L1 optimum distance from published point | 0.0111 |
| Chi-square optimum distance from published point | 0.0054 |
| Distance between deterministic optima | 0.0161 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | — |
| Algorithm | — |
| Samples per ensemble | — |
| Retained draws represented here | 0 |
| Maximum R-hat | — |
| Minimum bulk ESS | — |
| Minimum tail ESS | — |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | — |
| Maximum absolute parameter correlation | — |
| Boundary contact | — |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
