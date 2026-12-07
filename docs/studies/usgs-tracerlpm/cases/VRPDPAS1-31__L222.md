:orphan:

# VRPDPAS1-31__L222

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
| fraction_component_1 | [0, 1] | 0.95618 | 0.95404 | 0.95618 | — | — | — |
| c1__mean_age | [0.01, 100] | 3.80669 | 2.92643 | 3.80669 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.21317 | 0.04213 | 4.21356 | 4.21356 | 4.29348 | 4.21357 | 1.90631 |
| 3He(trit) | 5.4346 | 0.20115 | 5.43372 | 5.4337 | 5.4346 | 5.43372 | 3.5014e-07 |
| SF6 | 6.95104 | 1.12087 | 6.72775 | 6.72775 | 6.95104 | 6.72775 | -8.663e-08 |
| 14C | 60.56953 | 3.02848 | 61.18303 | 61.18301 | 60.88683 | 61.18301 | 0.10477 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.25122 |
| Relative L1 at L1 optimum (%) | 2.43017 |
| Relative L1 at chi-square optimum (%) | 4.25093 |
| Published chi-square | 0.08083 |
| Chi-square at L1 optimum | 3.64499 |
| Chi-square at chi-square optimum | 0.08083 |
| L1 optimum distance from published point | 0.00641 |
| Chi-square optimum distance from published point | 1.3135e-07 |
| Distance between deterministic optima | 0.00641 |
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
