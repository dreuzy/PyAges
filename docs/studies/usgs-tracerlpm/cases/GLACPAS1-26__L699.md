:orphan:

# GLACPAS1-26__L699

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
| fraction_component_1 | [0, 1] | 0.48868 | 0.48867 | 0.48867 | — | — | — |
| c1__model_parameter_1 | [1e-06, 15.17148] | 2.8343 | 2.83411 | 2.83411 | — | — | — |
| c2__mean_age | [0.01, 33559] | 11186 | 11184 | 11184 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.64577 | 0.36458 | 3.64577 | 3.64577 | 3.64577 | 3.64577 | -7.038e-09 |
| 3He(trit) | 34.11301 | 6.8226 | 34.11299 | 34.11231 | 34.11301 | 34.11301 | 4.1658e-15 |
| 14C | 74.8 | 7.48 | 74.7999 | 74.79824 | 74.8 | 74.8 | -7.5994e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00448 |
| Relative L1 at L1 optimum (%) | 7.038e-08 |
| Relative L1 at chi-square optimum (%) | 1.3374e-13 |
| Published chi-square | 6.6269e-08 |
| Chi-square at L1 optimum | 4.9534e-17 |
| Chi-square at chi-square optimum | 6.1363e-29 |
| L1 optimum distance from published point | 3.2525e-05 |
| Chi-square optimum distance from published point | 3.2524e-05 |
| Distance between deterministic optima | 7.0903e-10 |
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
