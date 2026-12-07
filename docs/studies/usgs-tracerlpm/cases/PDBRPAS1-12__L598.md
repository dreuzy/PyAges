:orphan:

# PDBRPAS1-12__L598

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 14.95122 | 14.95148 | 14.94352 | 14.48383 | [13.98104, 15.08095] | 0.03797 |
| model_parameter_1 | [1e-06, 10] | 0.17441 | 0.18023 | 0.17989 | 0.20046 | [0.17313, 0.2319] | 0.14658 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.47335 | 0.54734 | 5.5196 | 5.47787 | 5.50459 | 5.50338 | 0.05707 |
| 3He(trit) | 11.34 | 2.268 | 11.2876 | 11.09896 | 11.34 | 11.31126 | -2.4854e-09 |
| SF6 | 4.91965 | 1.18621 | 4.61392 | 4.67828 | 4.68489 | 4.6861 | -0.1979 |
| 14C | 122.82303 | 24.56461 | 108.68909 | 108.48015 | 108.49021 | 108.48347 | -0.58347 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 18.792 |
| Relative L1 at L1 optimum (%) | 17.01196 |
| Relative L1 at chi-square optimum (%) | 17.22439 |
| Published chi-square | 0.39369 |
| Chi-square at L1 optimum | 0.38286 |
| Chi-square at chi-square optimum | 0.3827 |
| L1 optimum distance from published point | 0.00041173 |
| Chi-square optimum distance from published point | 0.00039131 |
| Distance between deterministic optima | 6.1252e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00956 |
| Minimum bulk ESS | 1479.86352 |
| Minimum tail ESS | 1235.49855 |
| Mean acceptance rate | 0.4378 |
| Minimum sampled relative L1 (%) | 17.01854 |
| Maximum absolute parameter correlation | 0.92506 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14.48383 | [13.98104, 15.08095] | 0.03797 |
| std | 9.17355 | [8.83924, 9.54468] | 0.03845 |
| p10 | 5.76317 | [5.20585, 6.40825] | 0.10432 |
| p25 | 8.11782 | [7.47286, 8.85535] | 0.08515 |
| p50 | 12.11585 | [11.42433, 12.89264] | 0.06059 |
| p75 | 18.22304 | [17.6369, 18.88815] | 0.03433 |
| p90 | 26.21426 | [25.82079, 26.61956] | 0.01524 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
