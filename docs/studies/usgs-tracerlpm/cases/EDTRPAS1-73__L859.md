:orphan:

# EDTRPAS1-73__L859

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
| Input variant | task_local_uz_overlay |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 195 corrigés |
| Compatibility class | UZ physique + cellules de chronique |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 15.60626 | 2.96654 | 15.60665 | — | — | — |
| model_parameter_1 | [1e-06, 10] | 0.05338 | 1e-06 | 0.05338 | — | — | — |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.37931 | 0.01379 | 1.37931 | 1.3793 | 1.75044 | 1.37931 | 26.90714 |
| SF6 | 8.51605 | 16362 | 2.83128 | 5.01771 | 8.41561 | 5.01763 | -6.139e-06 |
| 14C | 85.53654 | 8.55365 | 85.53654 | 85.53624 | 78.46951 | 85.53656 | -0.8262 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 41.08056 |
| Relative L1 at L1 optimum (%) | 36.34861 |
| Relative L1 at chi-square optimum (%) | 41.08039 |
| Published chi-square | 7.7889e-07 |
| Chi-square at L1 optimum | 724.67685 |
| Chi-square at chi-square optimum | 4.5724e-08 |
| L1 optimum distance from published point | 0.08946 |
| Chi-square optimum distance from published point | 2.7691e-06 |
| Distance between deterministic optima | 0.08947 |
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
