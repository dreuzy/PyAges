:orphan:

# GLACPAS1-57__L701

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
| fraction_component_1 | [0, 1] | 0.38283 | 0.18124 | 0.18799 | — | — | — |
| c1__model_parameter_1 | [1e-06, 17.18794] | 3.23759 | 6.90719 | 4.42463 | — | — | — |
| c2__mean_age | [0.01, 10040] | 3346.63929 | 2167.21716 | 2196.65809 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.24138 | 0.12414 | 2.62216 | 2.62216 | 1.24138 | 1.25746 | 1.1812e-09 |
| 3He(trit) | 7.14749 | 1.4295 | 7.72974 | 7.72946 | 9.17912 | 9.11802 | 1.42122 |
| 14C | 81.2 | 8.12 | 81.35968 | 81.3583 | 81.2 | 81.1995 | 1.6486e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 119.56702 |
| Relative L1 at L1 optimum (%) | 28.42441 |
| Relative L1 at chi-square optimum (%) | 28.86519 |
| Published chi-square | 123.88667 |
| Chi-square at L1 optimum | 2.01987 |
| Chi-square at chi-square optimum | 1.91697 |
| L1 optimum distance from published point | 0.18259 |
| Chi-square optimum distance from published point | 0.13645 |
| Distance between deterministic optima | 0.0835 |
| Classification | minima L1 et χ² distincts |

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
