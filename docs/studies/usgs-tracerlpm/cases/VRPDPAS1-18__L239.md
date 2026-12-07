:orphan:

# VRPDPAS1-18__L239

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
| fraction_component_1 | [0, 1] | 0.65026 | 0.66723 | 0.66206 | — | — | — |
| c1__mean_age | [0.01, 100] | 3.10746 | 3.49022 | 3.44389 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.76176 | 0.04762 | 4.76322 | 4.76321 | 4.76176 | 4.75933 | -6.5728e-07 |
| 3He(trit) | 3.68339 | 0.14323 | 3.72639 | 3.72639 | 3.68339 | 3.71278 | -1.5503e-14 |
| SF6 | 4.32742 | 0.6536 | 5.46081 | 5.46081 | 5.47012 | 5.45441 | 1.74832 |
| 14C | 62.76876 | 3.13844 | 61.6304 | 61.63036 | 61.57775 | 61.61009 | -0.37949 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 29.20234 |
| Relative L1 at L1 optimum (%) | 28.30344 |
| Relative L1 at chi-square optimum (%) | 28.73765 |
| Published chi-square | 3.22963 |
| Chi-square at L1 optimum | 3.20065 |
| Chi-square at chi-square optimum | 3.15413 |
| L1 optimum distance from published point | 0.0123 |
| Chi-square optimum distance from published point | 0.00867 |
| Distance between deterministic optima | 0.00367 |
| Classification | minimum commun, déplacement modéré |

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
