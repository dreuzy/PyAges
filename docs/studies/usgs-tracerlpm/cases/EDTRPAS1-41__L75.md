:orphan:

# EDTRPAS1-41__L75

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
| fraction_component_1 | [0, 1] | 0.88594 | 0.80886 | 0.88592 | — | — | — |
| c1__mean_age | [0.01, 100] | 25.98002 | 21.08803 | 25.97725 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.83386 | 0.00834 | 0.83428 | 0.83428 | 0.83386 | 0.83428 | 2.3841e-06 |
| 3He(trit) | 6.8 | 1.73 | 3.11765 | 3.11765 | 2.37625 | 3.11704 | -2.55708 |
| SF6 | 2.98184 | 0.60497 | 2.33861 | 2.33861 | 2.98184 | 2.33906 | -4.4044e-15 |
| 14C | 73.868 | 7.3868 | 73.04716 | 73.04705 | 70.17242 | 73.04544 | -0.50029 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 76.88544 |
| Relative L1 at L1 optimum (%) | 70.05811 |
| Relative L1 at chi-square optimum (%) | 76.88184 |
| Published chi-square | 5.67599 |
| Chi-square at L1 optimum | 6.78896 |
| Chi-square at chi-square optimum | 5.67599 |
| L1 optimum distance from published point | 0.06456 |
| Chi-square optimum distance from published point | 2.2787e-05 |
| Distance between deterministic optima | 0.06454 |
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
