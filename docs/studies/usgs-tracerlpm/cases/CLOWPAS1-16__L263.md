:orphan:

# CLOWPAS1-16__L263

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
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
| mean_age | [0.01, 100] | 25.21689 | 25.54312 | 25.29004 | 25.63408 | [25.35554, 25.94867] | 0.01157 |
| model_parameter_1 | [1e-06, 36.57136] | 7.11427 | 7.73443 | 6.83877 | 10.34226 | [7.18909, 15.81429] | 0.41699 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.67712 | 0.08386 | 1.67338 | 1.65572 | 1.64812 | 1.66478 | -0.34584 |
| 3He(trit) | 5.6 | 0.42 | 5.61203 | 5.53236 | 5.6 | 5.6361 | -9.9256e-09 |
| SF6 | 2.07094 | 0.30817 | 2.0899 | 2.13732 | 2.07094 | 2.1273 | -2.2192e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.68875 |
| Relative L1 at L1 optimum (%) | 1.72919 |
| Relative L1 at chi-square optimum (%) | 4.1016 |
| Published chi-square | 0.13742 |
| Chi-square at L1 optimum | 0.1196 |
| Chi-square at chi-square optimum | 0.06248 |
| L1 optimum distance from published point | 0.01221 |
| Chi-square optimum distance from published point | 0.00535 |
| Distance between deterministic optima | 0.01741 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00754 |
| Minimum bulk ESS | 1037.60478 |
| Minimum tail ESS | 1053.54899 |
| Mean acceptance rate | 0.43157 |
| Minimum sampled relative L1 (%) | 1.97162 |
| Maximum absolute parameter correlation | 0.37275 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 25.63408 | [25.35554, 25.94867] | 0.01157 |
| std | 2.27503 | [1.51837, 3.10518] | 0.34874 |
| p10 | 23.67189 | [22.70803, 24.30222] | 0.03367 |
| p25 | 24.07043 | [23.2809, 24.60977] | 0.0276 |
| p50 | 24.94059 | [24.52974, 25.33237] | 0.01609 |
| p75 | 26.57923 | [26.18614, 26.81175] | 0.01177 |
| p90 | 28.69997 | [27.56093, 29.4777] | 0.03339 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
