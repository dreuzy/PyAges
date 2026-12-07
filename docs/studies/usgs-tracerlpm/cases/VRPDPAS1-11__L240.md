:orphan:

# VRPDPAS1-11__L240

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
| Compatibility class | DM : grille interne et arrêt TracerLPM |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.62241 | 0.61252 | 0.62241 | — | — | — |
| c1__mean_age | [0.01, 100] | 0.88243 | 0.93682 | 0.88245 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.11285 | 0.05113 | 5.11315 | 5.11313 | 5.11294 | 5.11313 | 0.0017 |
| 3He(trit) | 5.26619 | 0.52662 | 5.12172 | 5.12169 | 5.26619 | 5.12173 | 8.9521e-08 |
| SF6 | 6.27161 | 1.22575 | 4.86382 | 4.86382 | 4.78026 | 4.8638 | -1.21668 |
| 14C | 63.25244 | 3.16262 | 63.30814 | 63.30804 | 63.30414 | 63.30804 | 0.01635 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 25.28413 |
| Relative L1 at L1 optimum (%) | 23.86278 |
| Relative L1 at chi-square optimum (%) | 25.28375 |
| Published chi-square | 1.3947 |
| Chi-square at L1 optimum | 1.48057 |
| Chi-square at chi-square optimum | 1.3947 |
| L1 optimum distance from published point | 0.007 |
| Chi-square optimum distance from published point | 1.7397e-06 |
| Distance between deterministic optima | 0.007 |
| Classification | point publié proche du minimum commun |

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
