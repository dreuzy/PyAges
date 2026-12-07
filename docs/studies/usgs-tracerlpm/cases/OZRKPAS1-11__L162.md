:orphan:

# OZRKPAS1-11__L162

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 13.72439 | 13.72441 | 9.74481 | 11.97231 | [8.94286, 15.10169] | 0.25721 |
| fraction_component_1 | [0, 1] | 0.06373 | 0.06038 | 0.05431 | 0.05728 | [0.0499, 0.0653] | 0.13445 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.19122 | 0.01912 | 0.20243 | 0.20185 | 0.19122 | 0.20245 | 2.4511e-09 |
| SF6 | 0.62292 | 0.12458 | 0.32833 | 0.33255 | 0.31504 | 0.33514 | -2.47127 |
| 14C | 67.6108 | 13.52216 | 67.92225 | 67.9062 | 67.77027 | 67.38503 | 0.01179 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 52.60837 |
| Relative L1 at L1 optimum (%) | 49.66125 |
| Relative L1 at chi-square optimum (%) | 52.40394 |
| Published chi-square | 5.74167 |
| Chi-square at L1 optimum | 6.10731 |
| Chi-square at chi-square optimum | 5.68076 |
| L1 optimum distance from published point | 0.00237 |
| Chi-square optimum distance from published point | 0.02892 |
| Distance between deterministic optima | 0.02847 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00811 |
| Minimum bulk ESS | 1344.64676 |
| Minimum tail ESS | 1799.70726 |
| Mean acceptance rate | 0.13093 |
| Minimum sampled relative L1 (%) | 49.64926 |
| Maximum absolute parameter correlation | 0.94154 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 3488.78227 | [3459.35095, 3515.79522] | 0.00809 |
| std | 996.23511 | [951.91825, 1041.42005] | 0.04492 |
| p10 | 2887.39527 | [2850.03203, 2917.0981] | 0.01161 |
| p25 | 3260.81903 | [3249.6693, 3270.73998] | 0.00323 |
| p50 | 3624.246 | [3618.39409, 3629.53882] | 0.00154 |
| p75 | 4002.39492 | [3998.48362, 4005.94797] | 0.00093249 |
| p90 | 4367.67655 | [4364.63284, 4370.44556] | 0.00066542 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
