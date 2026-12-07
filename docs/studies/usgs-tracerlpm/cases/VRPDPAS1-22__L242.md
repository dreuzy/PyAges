:orphan:

# VRPDPAS1-22__L242

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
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
| fraction_component_1 | [0, 1] | 0.56957 | 0.58498 | 0.62159 | — | — | — |
| c1__mean_age | [0.01, 100] | 10.36013 | 10.82723 | 12.13817 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.52038 | 0.0352 | 3.52026 | 3.52026 | 3.52024 | 3.52038 | -0.00397 |
| 3He(trit) | 8.23571 | 0.17575 | 8.22229 | 8.22227 | 8.19017 | 8.22756 | -0.25913 |
| SF6 | 3.18626 | 0.55893 | 3.01312 | 3.01312 | 3.03357 | 3.04081 | -0.27318 |
| 14C | 57.41722 | 2.87086 | 57.24825 | 57.24813 | 57.41722 | 57.88859 | -1.001e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.89497 |
| Relative L1 at L1 optimum (%) | 5.34893 |
| Relative L1 at chi-square optimum (%) | 5.48504 |
| Published chi-square | 0.10529 |
| Chi-square at L1 optimum | 0.14179 |
| Chi-square at chi-square optimum | 0.09683 |
| L1 optimum distance from published point | 0.01138 |
| Chi-square optimum distance from published point | 0.03887 |
| Distance between deterministic optima | 0.0275 |
| Classification | dépendance modérée à la fonction objectif |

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
