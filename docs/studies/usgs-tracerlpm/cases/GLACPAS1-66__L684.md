:orphan:

# GLACPAS1-66__L684

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-PEM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 3 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.73058 | 0.7361 | 0.73059 | — | — | — |
| c1__mean_age | [0.01, 100] | 25.76072 | 25.78245 | 25.76026 | — | — | — |
| c2__mean_age | [0.01, 10884] | 3627.99215 | 3813.38418 | 3627.6039 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.23511 | 0.52351 | 5.2499 | 5.2499 | 5.29404 | 5.24987 | 0.11257 |
| 3He(trit) | 36.69956 | 7.33991 | 36.41646 | 36.41633 | 36.69653 | 36.41485 | -0.00041173 |
| SF6 | 1.63627 | 0.32725 | 1.62643 | 1.62643 | 1.63627 | 1.6265 | -5.2055e-12 |
| 14C | 105 | 10.5 | 104.99999 | 104.99935 | 105 | 105.00024 | -2.9775e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.65651 |
| Relative L1 at L1 optimum (%) | 1.13394 |
| Relative L1 at chi-square optimum (%) | 1.65525 |
| Published chi-square | 0.00319 |
| Chi-square at L1 optimum | 0.01267 |
| Chi-square at chi-square optimum | 0.00319 |
| L1 optimum distance from published point | 0.01034 |
| Chi-square optimum distance from published point | 2.1568e-05 |
| Distance between deterministic optima | 0.01036 |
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
