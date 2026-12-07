:orphan:

# EDTRPAS1-42__L69

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not sampled in the standard posterior campaign.

> This historical-compatibility case was evaluated deterministically
> but was outside the 705-case standard posterior campaign.

## Identity

| Field | Value |
|---|---|
| Study area | EDTRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | DM : grille interne et arrêt TracerLPM |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 31.37479 | 28.23806 | 31.37484 | — | — | — |
| model_parameter_1 | [1e-06, 10] | 0.00695 | 0.03588 | 0.00695 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.9906 | 0.00991 | 0.99692 | 0.99692 | 1.13764 | 0.99692 | 14.84437 |
| 3He(trit) | 6.625 | 0.555 | 5.1504 | 5.15039 | 6.625 | 5.1504 | -4.2765e-07 |
| SF6 | 2.14027 | 0.3977 | 1.65254 | 1.65254 | 2.36947 | 1.65253 | 0.57634 |
| 14C | 72.62237 | 7.26224 | 71.88387 | 71.88379 | 70.63524 | 71.88382 | -0.27363 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 46.70138 |
| Relative L1 at L1 optimum (%) | 28.28998 |
| Relative L1 at chi-square optimum (%) | 46.70168 |
| Published chi-square | 8.98095 |
| Chi-square at L1 optimum | 220.76241 |
| Chi-square at chi-square optimum | 8.98095 |
| L1 optimum distance from published point | 0.02228 |
| Chi-square optimum distance from published point | 3.9633e-07 |
| Distance between deterministic optima | 0.02228 |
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
