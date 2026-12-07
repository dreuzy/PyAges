:orphan:

# CMORPAS1-22__L754

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | Chronique : cellules constantes + bord ancien |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 25.78191 | 90.66936 | 100 | — | — | — |
| model_parameter_1 | [1e-06, 10] | 0.05537 | 5 | 5.43968 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.05329 | 0.60533 | 7.00992 | 7.00988 | 7.3667 | 7.27468 | 2.16974 |
| 3He(trit) | 41.99858 | 0.87155 | 41.37596 | 41.37571 | 41.99858 | 42.06854 | 4.3633e-11 |
| 14C | 95.39598 | 9.5396 | 118.26251 | 118.2618 | 106.66393 | 106.65678 | 1.18118 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 41.25515 |
| Relative L1 at L1 optimum (%) | 33.50915 |
| Relative L1 at chi-square optimum (%) | 32.14805 |
| Published chi-square | 8.75331 |
| Chi-square at L1 optimum | 6.10295 |
| Chi-square at chi-square optimum | 5.47104 |
| L1 optimum distance from published point | 0.5769 |
| Chi-square optimum distance from published point | 0.6484 |
| Distance between deterministic optima | 0.07294 |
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
