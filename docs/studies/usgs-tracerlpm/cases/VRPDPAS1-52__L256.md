:orphan:

# VRPDPAS1-52__L256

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
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | DM : grille interne et arrêt TracerLPM |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.24986 | 0.24994 | 0.24985 | — | — | — |
| c1__mean_age | [0.01, 108.67778] | 36.22593 | 36.22399 | 36.22623 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.57994 | 0.0158 | 1.57976 | 1.57975 | 1.57994 | 1.57975 | -3.0521e-10 |
| 3He(trit) | 19.65178 | 0.22556 | 19.65364 | 19.65316 | 19.65177 | 19.65363 | -1.2267e-05 |
| 14C | 40.91533 | 2.04577 | 41.1611 | 41.15955 | 41.16285 | 41.15932 | 0.12099 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.61599 |
| Relative L1 at L1 optimum (%) | 0.60497 |
| Relative L1 at chi-square optimum (%) | 0.61751 |
| Published chi-square | 0.01443 |
| Chi-square at L1 optimum | 0.01464 |
| Chi-square at chi-square optimum | 0.01443 |
| L1 optimum distance from published point | 5.3858e-05 |
| Chi-square optimum distance from published point | 4.8445e-06 |
| Distance between deterministic optima | 5.8623e-05 |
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
