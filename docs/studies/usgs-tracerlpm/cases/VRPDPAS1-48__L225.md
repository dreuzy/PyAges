:orphan:

# VRPDPAS1-48__L225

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
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.91581 | 0.91577 | 0.91581 | — | — | — |
| c1__mean_age | [0.01, 100] | 4.95922 | 4.95959 | 4.95921 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.13166 | 0.05132 | 5.13166 | 5.13167 | 5.13166 | 5.13167 | -5.1923e-14 |
| 3He(trit) | 10.14342 | 1.50584 | 10.13882 | 10.1388 | 10.14342 | 10.13882 | -3.5389e-15 |
| 14C | 71.77253 | 3.58863 | 71.85963 | 71.8596 | 71.86099 | 71.85961 | 0.02465 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.16708 |
| Relative L1 at L1 optimum (%) | 0.12326 |
| Relative L1 at chi-square optimum (%) | 0.16689 |
| Published chi-square | 0.00059818 |
| Chi-square at L1 optimum | 0.00060771 |
| Chi-square at chi-square optimum | 0.00059818 |
| L1 optimum distance from published point | 3.1631e-05 |
| Chi-square optimum distance from published point | 1.7733e-07 |
| Distance between deterministic optima | 3.1458e-05 |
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
