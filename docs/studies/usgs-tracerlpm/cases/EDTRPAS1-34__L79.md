:orphan:

# EDTRPAS1-34__L79

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | EDTRPAS1 |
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
| fraction_component_1 | [0, 1] | 0.7841 | 0.8101 | 0.7841 | — | — | — |
| c1__mean_age | [0.01, 100] | 31.14967 | 30.73126 | 31.14969 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.7931 | 0.00793 | 0.79329 | 0.79329 | 0.80827 | 0.79329 | 1.9118 |
| 3He(trit) | 4.92 | 0.72 | 4.69682 | 4.6968 | 4.56501 | 4.6968 | -0.49304 |
| SF6 | 1.44296 | 0.30256 | 1.34509 | 1.34508 | 1.44296 | 1.34508 | 2.3058e-11 |
| 14C | 70.79745 | 7.07974 | 70.89511 | 70.89472 | 71.45992 | 70.89474 | 0.09357 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 11.48039 |
| Relative L1 at L1 optimum (%) | 10.06276 |
| Relative L1 at chi-square optimum (%) | 11.48043 |
| Published chi-square | 0.20148 |
| Chi-square at L1 optimum | 3.90684 |
| Chi-square at chi-square optimum | 0.20148 |
| L1 optimum distance from published point | 0.01862 |
| Chi-square optimum distance from published point | 2.778e-07 |
| Distance between deterministic optima | 0.01862 |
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
