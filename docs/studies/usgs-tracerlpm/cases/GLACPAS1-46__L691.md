:orphan:

# GLACPAS1-46__L691

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.61328 | 0.61328 | 0.61328 | — | — | — |
| c1__model_parameter_1 | [1e-06, 10] | 0.77641 | 0.7762 | 0.7762 | — | — | — |
| c2__mean_age | [0.01, 6039.59104] | 2013.19701 | 2010.91006 | 2010.91008 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.07837 | 0.50784 | 5.07836 | 5.07829 | 5.07837 | 5.07837 | 2.3261e-13 |
| 3He(trit) | 43.02137 | 8.60427 | 43.02103 | 43.01706 | 43.02137 | 43.02137 | -7.5564e-08 |
| 14C | 99 | 9.9 | 98.99999 | 98.99213 | 99 | 99 | -6.2485e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.01955 |
| Relative L1 at L1 optimum (%) | 1.5114e-06 |
| Relative L1 at chi-square optimum (%) | 5.0146e-12 |
| Published chi-square | 9.0822e-07 |
| Chi-square at L1 optimum | 5.71e-15 |
| Chi-square at chi-square optimum | 4.8453e-26 |
| L1 optimum distance from published point | 0.00021893 |
| Chi-square optimum distance from published point | 0.00021893 |
| Distance between deterministic optima | 2.9573e-09 |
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
