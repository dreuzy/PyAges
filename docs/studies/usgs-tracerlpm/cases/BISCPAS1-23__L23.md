:orphan:

# BISCPAS1-23__L23

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 19.09105 | 17.19078 | 19.10237 | 16.68315 | [14.73516, 19.47025] | 0.14191 |
| model_parameter_1 | [1e-06, 10] | 0.02965 | 0.08629 | 0.03742 | 0.09444 | [0.04042, 0.15045] | 0.58256 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.07524 | 0.10752 | 1.15038 | 1.13747 | 1.25783 | 1.14695 | 1.6982 |
| 3He(trit) | 2.52 | 0.504 | 2.29618 | 2.26686 | 2.52 | 2.33091 | -7.2404e-08 |
| SF6 | 5.3488 | 1.06976 | 3.97777 | 4.04178 | 4.5204 | 4.04757 | -0.77438 |
| 14C | 80.16955 | 16.03391 | 82.27901 | 82.1218 | 81.39724 | 82.18418 | 0.07657 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 42.70439 |
| Relative L1 at L1 optimum (%) | 34.00104 |
| Relative L1 at chi-square optimum (%) | 41.0136 |
| Published chi-square | 2.0949 |
| Chi-square at L1 optimum | 3.48941 |
| Chi-square at chi-square optimum | 2.08095 |
| L1 optimum distance from published point | 0.01402 |
| Chi-square optimum distance from published point | 0.00055538 |
| Distance between deterministic optima | 0.01395 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00773 |
| Minimum bulk ESS | 738.96648 |
| Minimum tail ESS | 1210.3581 |
| Mean acceptance rate | 0.0372 |
| Minimum sampled relative L1 (%) | 33.96883 |
| Maximum absolute parameter correlation | 0.97506 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.68315 | [14.73516, 19.47025] | 0.14191 |
| std | 7.24983 | [5.5539, 8.10144] | 0.1757 |
| p10 | 8.93994 | [6.65877, 13.09338] | 0.35988 |
| p25 | 11.48336 | [9.03699, 15.51661] | 0.28213 |
| p50 | 15.26021 | [12.83631, 18.74196] | 0.1935 |
| p75 | 20.32876 | [18.36028, 22.55344] | 0.10313 |
| p90 | 26.07889 | [25.10849, 27.02221] | 0.03669 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
