:orphan:

# BISCPAS1-19__L19

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 17.05522 | 17.05525 | 16.93295 | 16.85215 | [16.23922, 17.52585] | 0.03817 |
| model_parameter_1 | [1e-06, 10] | 0.10324 | 0.10617 | 0.10908 | 0.11037 | [0.09578, 0.12614] | 0.13756 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.30094 | 0.13009 | 1.30119 | 1.2892 | 1.2944 | 1.30106 | -0.05031 |
| 3He(trit) | 2.82 | 0.564 | 2.81942 | 2.76609 | 2.82 | 2.81973 | -8.8668e-08 |
| 14C | 86.54969 | 17.30994 | 86.99834 | 86.81438 | 86.82789 | 86.76257 | 0.01607 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.12033 |
| Relative L1 at L1 optimum (%) | 0.82455 |
| Relative L1 at chi-square optimum (%) | 0.26432 |
| Published chi-square | 0.01752 |
| Chi-square at L1 optimum | 0.00279 |
| Chi-square at chi-square optimum | 0.00015227 |
| L1 optimum distance from published point | 0.0002068 |
| Chi-square optimum distance from published point | 0.00095817 |
| Distance between deterministic optima | 0.00088911 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00766 |
| Minimum bulk ESS | 1477.70155 |
| Minimum tail ESS | 1300.90609 |
| Mean acceptance rate | 0.1508 |
| Minimum sampled relative L1 (%) | 0.32815 |
| Maximum absolute parameter correlation | 0.94533 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.85215 | [16.23922, 17.52585] | 0.03817 |
| std | 7.92089 | [7.63141, 8.20388] | 0.03614 |
| p10 | 8.57268 | [7.86275, 9.3425] | 0.08631 |
| p25 | 11.20052 | [10.44378, 12.01338] | 0.07007 |
| p50 | 15.20182 | [14.46196, 16.01005] | 0.05092 |
| p75 | 20.68943 | [20.07364, 21.36427] | 0.03119 |
| p90 | 27.26126 | [26.81453, 27.69887] | 0.01622 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
