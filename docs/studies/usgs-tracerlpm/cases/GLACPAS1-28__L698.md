:orphan:

# GLACPAS1-28__L698

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EPM-DM |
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
| fraction_component_1 | [0, 1] | 0.49381 | 0.49381 | 0.49381 | — | — | — |
| c1__model_parameter_1 | [1e-06, 10] | 0.26959 | 0.26962 | 0.26962 | — | — | — |
| c2__mean_age | [0.01, 39113] | 13038 | 13036 | 13036 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.33856 | 0.43386 | 4.33855 | 4.33856 | 4.33856 | 4.33856 | -6.2548e-08 |
| 3He(trit) | 54.20782 | 5.42078 | 54.20765 | 54.20698 | 54.20782 | 54.20782 | 1.5729e-14 |
| 14C | 70 | 7 | 69.99989 | 69.99845 | 70 | 70 | -9.233e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00377 |
| Relative L1 at L1 optimum (%) | 6.2557e-07 |
| Relative L1 at chi-square optimum (%) | 4.7039e-12 |
| Published chi-square | 7.2792e-08 |
| Chi-square at L1 optimum | 3.9122e-15 |
| Chi-square at chi-square optimum | 2.07e-25 |
| L1 optimum distance from published point | 2.1909e-05 |
| Chi-square optimum distance from published point | 2.1904e-05 |
| Distance between deterministic optima | 5.0354e-09 |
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
