:orphan:

# GLACPAS1-36__L695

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
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.56162 | 0.56163 | 0.56162 | — | — | — |
| c1__mean_age | [0.01, 100] | 30.08952 | 30.08953 | 30.08956 | — | — | — |
| c2__mean_age | [0.01, 8415.52405] | 2805.17468 | 2805.17468 | 2804.8656 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.75549 | 0.47555 | 4.75577 | 4.75548 | 4.75552 | 4.75549 | 6.8956e-05 |
| 3He(trit) | 38.00823 | 7.60165 | 38.00863 | 38.00797 | 38.00823 | 38.00823 | -4.4798e-09 |
| 14C | 102 | 10.2 | 102.00001 | 101.99911 | 101.99932 | 102 | -6.7099e-05 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00163 |
| Relative L1 at L1 optimum (%) | 0.00136 |
| Relative L1 at chi-square optimum (%) | 2.5285e-06 |
| Published chi-square | 8.8066e-09 |
| Chi-square at L1 optimum | 9.2573e-09 |
| Chi-square at chi-square optimum | 1.8741e-14 |
| L1 optimum distance from published point | 2.0914e-06 |
| Chi-square optimum distance from published point | 2.1254e-05 |
| Distance between deterministic optima | 2.1497e-05 |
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
