:orphan:

# EDTRPAS1-32__L64

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | EDTRPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 28.15821 | 28.60051 | 28.15819 | — | — | — |
| model_parameter_1 | [1e-06, 10] | 0.01506 | 0.03692 | 0.01506 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.98119 | 0.00981 | 0.98163 | 0.98163 | 1.17001 | 0.98163 | 19.2439 |
| 3He(trit) | 7.23 | 2.72 | 4.18789 | 4.18786 | 7.23 | 4.18789 | -4.1718e-09 |
| SF6 | 2.30206 | 0.38988 | 2.23994 | 2.23993 | 2.30197 | 2.23994 | -0.00022549 |
| 14C | 66.75239 | 6.67524 | 70.04888 | 70.04874 | 70.95559 | 70.04875 | 0.62967 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 49.75789 |
| Relative L1 at L1 optimum (%) | 25.54443 |
| Relative L1 at chi-square optimum (%) | 49.75759 |
| Published chi-square | 1.5221 |
| Chi-square at L1 optimum | 370.72422 |
| Chi-square at chi-square optimum | 1.5221 |
| L1 optimum distance from published point | 0.00349 |
| Chi-square optimum distance from published point | 1.3347e-07 |
| Distance between deterministic optima | 0.00349 |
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
