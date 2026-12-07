:orphan:

# GLACPAS1-71__L702

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EMM-DM |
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
| fraction_component_1 | [0, 1] | 0.34896 | 0.38341 | 0.34896 | — | — | — |
| c1__mean_age | [0.01, 100] | 16.73079 | 17.38916 | 16.73118 | — | — | — |
| c2__mean_age | [0.01, 19995] | 6665.15436 | 7339.32772 | 6664.50885 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.4232 | 0.24232 | 2.49891 | 2.49891 | 2.75488 | 2.49892 | 1.36877 |
| 3He(trit) | 17.27019 | 3.45404 | 16.01991 | 16.01949 | 17.27019 | 16.01983 | -8.4207e-09 |
| SF6 | 1.7819 | 0.35638 | 1.57415 | 1.57415 | 1.69595 | 1.57413 | -0.24118 |
| 14C | 70 | 7 | 69.99991 | 69.99785 | 70 | 70.00022 | 2.0951e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 22.02895 |
| Relative L1 at L1 optimum (%) | 18.51121 |
| Relative L1 at chi-square optimum (%) | 22.02541 |
| Published chi-square | 0.56859 |
| Chi-square at L1 optimum | 1.93169 |
| Chi-square at chi-square optimum | 0.56859 |
| L1 optimum distance from published point | 0.02809 |
| Chi-square optimum distance from published point | 1.8769e-05 |
| Distance between deterministic optima | 0.0281 |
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
