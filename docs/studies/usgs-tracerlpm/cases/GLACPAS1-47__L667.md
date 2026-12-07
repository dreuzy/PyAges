:orphan:

# GLACPAS1-47__L667

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6 |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 3.29655 | 3.30771 | 2.8077 | 2.45676 | [1.76351, 2.98572] | 0.24874 |
| model_parameter_1 | [1e-06, 10] | 0.07963 | 0.05639 | 1.24647 | 1.87719 | [1.03225, 5.9721] | 1.31576 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 12.5047 | 1.25047 | 12.54866 | 12.41481 | 12.5047 | 12.58108 | 1.8453e-08 |
| 3He(trit) | 2.54415 | 0.50883 | 2.52163 | 2.50884 | 2.54415 | 2.54111 | 9.7616e-10 |
| SF6 | 7.76674 | 1.55335 | 7.12984 | 7.22047 | 7.21756 | 7.39852 | -0.35354 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 9.14008 |
| Relative L1 at L1 optimum (%) | 7.07088 |
| Relative L1 at chi-square optimum (%) | 5.47114 |
| Published chi-square | 0.13365 |
| Chi-square at L1 optimum | 0.12499 |
| Chi-square at chi-square optimum | 0.05996 |
| L1 optimum distance from published point | 0.00164 |
| Chi-square optimum distance from published point | 0.08258 |
| Distance between deterministic optima | 0.08423 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02662 |
| Minimum bulk ESS | 418.30357 |
| Minimum tail ESS | 757.44865 |
| Mean acceptance rate | 0.5916 |
| Minimum sampled relative L1 (%) | 5.24908 |
| Maximum absolute parameter correlation | 0.87296 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2.45676 | [1.76351, 2.98572] | 0.24874 |
| std | 4.74513 | [4.2252, 6.05487] | 0.19279 |
| p10 | 0.20932 | [0.05168, 0.41831] | 0.87576 |
| p25 | 0.38704 | [0.10209, 0.72972] | 0.8108 |
| p50 | 0.8908 | [0.27127, 1.5071] | 0.69367 |
| p75 | 2.36973 | [0.94833, 3.38282] | 0.51366 |
| p90 | 5.81019 | [3.51232, 6.93414] | 0.29447 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
