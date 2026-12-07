:orphan:

# PDBRPAS1-06__L592

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 117.06326] | 39.02109 | 35.12641 | 36.58913 | 42.56685 | [35.60774, 55.28977] | 0.23119 |
| model_parameter_1 | [1e-06, 10] | 0.00964 | 0.13633 | 1e-06 | 0.2393 | [0.14521, 0.32025] | 0.36574 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 7.54545 | 0.75455 | 5.90403 | 5.67524 | 4.70063 | 5.88441 | -3.77024 |
| 3He(trit) | 48.09 | 9.618 | 62.65046 | 60.17256 | 48.09 | 40.21893 | -1.8996e-10 |
| 14C | 115.17653 | 23.03531 | 138.06814 | 137.54198 | 121.3412 | 131.67495 | 0.26762 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 69.32924 |
| Relative L1 at L1 optimum (%) | 43.05482 |
| Relative L1 at chi-square optimum (%) | 52.70566 |
| Published chi-square | 8.66426 |
| Chi-square at L1 optimum | 14.28637 |
| Chi-square at chi-square optimum | 6.02879 |
| L1 optimum distance from published point | 0.02518 |
| Chi-square optimum distance from published point | 0.01471 |
| Distance between deterministic optima | 0.01308 |
| Classification | dépendance modérée à la fonction objectif |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01278 |
| Minimum bulk ESS | 607.88561 |
| Minimum tail ESS | 725.83283 |
| Mean acceptance rate | 0.06613 |
| Minimum sampled relative L1 (%) | 43.08307 |
| Maximum absolute parameter correlation | 0.873 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 42.56685 | [35.60774, 55.28977] | 0.23119 |
| std | 29.50375 | [19.27099, 44.29357] | 0.42406 |
| p10 | 16.03767 | [15.28878, 17.97683] | 0.0838 |
| p25 | 22.77044 | [21.72773, 26.02658] | 0.0944 |
| p50 | 34.51791 | [31.30249, 42.17] | 0.15742 |
| p75 | 53.7342 | [44.34284, 69.86587] | 0.23749 |
| p90 | 79.50057 | [60.74433, 109.40532] | 0.30604 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
