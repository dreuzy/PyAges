:orphan:

# GLACPAS1-77__L694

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
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 4 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.56475 | 0.56474 | 0.56474 | — | — | — |
| c1__mean_age | [0.01, 100] | 26.53204 | 26.53206 | 26.53192 | — | — | — |
| c1__model_parameter_1 | [1e-06, 10] | 0.0388 | 0.03881 | 0.03881 | — | — | — |
| c2__mean_age | [0.01, 52053] | 17351 | 17348 | 17347 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.27586 | 0.22759 | 2.27587 | 2.27585 | 2.27588 | 2.27586 | 8.258e-05 |
| 3He(trit) | 15.45797 | 3.09159 | 15.45797 | 15.45738 | 15.45797 | 15.45797 | -2.6047e-07 |
| SF6 | 1.15751 | 0.2315 | 1.15751 | 1.15751 | 1.1575 | 1.15751 | -1.0603e-05 |
| 14C | 75 | 7.5 | 74.9999 | 74.99836 | 75 | 75 | -1.8e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00646 |
| Relative L1 at L1 optimum (%) | 0.00104 |
| Relative L1 at chi-square optimum (%) | 5.2621e-05 |
| Published chi-square | 8.6654e-08 |
| Chi-square at L1 optimum | 6.9319e-09 |
| Chi-square at chi-square optimum | 3.0919e-12 |
| L1 optimum distance from published point | 2.825e-05 |
| Chi-square optimum distance from published point | 4.0137e-05 |
| Distance between deterministic optima | 1.2135e-05 |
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
