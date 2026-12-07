:orphan:

# METXPAS1-38__L357

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | EPM |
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
| mean_age | [0.01, 612.67935] | 204.22645 | 200.49102 | 200.49103 | 200.84479 | [193.06987, 208.9996] | 0.03966 |
| model_parameter_1 | [1e-06, 10] | 0.01605 | 0.01942 | 0.01942 | 0.01921 | [0.0138, 0.02533] | 0.30014 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.279 | 0.1279 | 1.279 | 1.26467 | 1.279 | 1.279 | 3.1735e-09 |
| SF6 | 0.57015 | 0.08552 | 0.57015 | 0.57866 | 0.57015 | 0.57015 | -7.8168e-07 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.61391 |
| Relative L1 at L1 optimum (%) | 1.1757e-05 |
| Relative L1 at chi-square optimum (%) | 2.1112e-10 |
| Published chi-square | 0.02247 |
| Chi-square at L1 optimum | 6.1104e-13 |
| Chi-square at chi-square optimum | 2.9561e-22 |
| L1 optimum distance from published point | 0.00432 |
| Chi-square optimum distance from published point | 0.00432 |
| Distance between deterministic optima | 4.4225e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00892 |
| Minimum bulk ESS | 1882.18803 |
| Minimum tail ESS | 1520.29741 |
| Mean acceptance rate | 0.0379 |
| Minimum sampled relative L1 (%) | 0.10155 |
| Maximum absolute parameter correlation | 0.85759 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 200.84479 | [193.06987, 208.9996] | 0.03966 |
| std | 197.09306 | [188.48835, 205.99789] | 0.04442 |
| p10 | 24.55928 | [24.0585, 25.11668] | 0.02154 |
| p25 | 60.48351 | [58.70447, 62.38145] | 0.0304 |
| p50 | 140.35865 | [135.27469, 145.85328] | 0.03768 |
| p75 | 277.0416 | [265.92182, 288.62243] | 0.04097 |
| p90 | 457.59065 | [438.64224, 477.35768] | 0.0423 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
