:orphan:

# NACPPASGB-54__L412

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | NACPPASG |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 20.92319 | 20.78508 | 20.78377 | 29.14076 | [19.47326, 66.51359] | 0.80712 |
| fraction_component_1 | [0, 1] | 0.46283 | 0.46794 | 0.46793 | 0.44461 | [0.32988, 0.69136] | 0.40652 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.82132 | 0.18213 | 1.82132 | 1.79799 | 1.82132 | 1.82132 | -7.7132e-10 |
| 14C | 94.44387 | 18.88877 | 94.44386 | 94.31548 | 94.4447 | 94.44386 | 4.4009e-05 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.41666 |
| Relative L1 at L1 optimum (%) | 0.00088018 |
| Relative L1 at chi-square optimum (%) | 7.7633e-06 |
| Published chi-square | 0.01645 |
| Chi-square at L1 optimum | 1.9368e-09 |
| Chi-square at chi-square optimum | 1.2473e-13 |
| L1 optimum distance from published point | 0.00374 |
| Chi-square optimum distance from published point | 0.00374 |
| Distance between deterministic optima | 1.116e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.04269 |
| Minimum bulk ESS | 116.9903 |
| Minimum tail ESS | 166.84692 |
| Mean acceptance rate | 0.2134 |
| Minimum sampled relative L1 (%) | 0.04935 |
| Maximum absolute parameter correlation | 0.71487 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1120.18098 | [663.25629, 1350.84738] | 0.30691 |
| std | 988.32048 | [894.73372, 1008.45943] | 0.05753 |
| p10 | 26.24816 | [17.23233, 56.70724] | 0.75196 |
| p25 | 30.26159 | [19.53643, 62.58084] | 0.71121 |
| p50 | 1652.86097 | [71.58499, 1803.66826] | 0.52397 |
| p75 | 2015.54993 | [1749.74187, 2072.7633] | 0.08013 |
| p90 | 2252.97464 | [2111.94832, 2292.84817] | 0.04015 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
