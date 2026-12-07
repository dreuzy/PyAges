:orphan:

# GLACPAS1-62__L673

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 15.19878 | 16.33626 | 14.11872 | 16.55315 | [16.00781, 17.80934] | 0.05442 |
| model_parameter_1 | [1e-06, 10] | 0.01522 | 0.02432 | 1e-06 | 0.03364 | [0.01416, 0.07716] | 0.93629 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.24765 | 0.42476 | 4.96945 | 4.89584 | 4.84631 | 4.67153 | 1.40939 |
| SF6 | 4.01744 | 0.80349 | 4.20296 | 4.26967 | 4.01744 | 4.51255 | -6.1542e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 21.53812 |
| Relative L1 at L1 optimum (%) | 14.09387 |
| Relative L1 at chi-square optimum (%) | 22.30311 |
| Published chi-square | 2.42719 |
| Chi-square at L1 optimum | 1.98637 |
| Chi-square at chi-square optimum | 1.37554 |
| L1 optimum distance from published point | 0.00807 |
| Chi-square optimum distance from published point | 0.00771 |
| Distance between deterministic optima | 0.01578 |
| Classification | dépendance modérée à la fonction objectif |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.16842 |
| Minimum bulk ESS | 26.69414 |
| Minimum tail ESS | 18.91641 |
| Mean acceptance rate | 0.62047 |
| Minimum sampled relative L1 (%) | 11.75693 |
| Maximum absolute parameter correlation | 0.9948 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.55315 | [16.00781, 17.80934] | 0.05442 |
| std | 4.29526 | [2.7323, 6.73719] | 0.4662 |
| p10 | 11.54827 | [9.44772, 13.19539] | 0.16226 |
| p25 | 13.45414 | [12.02277, 14.74275] | 0.10108 |
| p50 | 15.91189 | [15.00877, 16.63671] | 0.05116 |
| p75 | 19.05747 | [17.83598, 20.96817] | 0.08218 |
| p90 | 22.27417 | [19.75935, 25.82431] | 0.13614 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
