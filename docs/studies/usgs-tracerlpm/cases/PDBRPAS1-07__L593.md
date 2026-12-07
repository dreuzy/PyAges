:orphan:

# PDBRPAS1-07__L593

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 27.47499 | 28.20099 | 28.20099 | 39.70809 | [27.46887, 64.7148] | 0.469 |
| model_parameter_1 | [1e-06, 10] | 0.13105 | 0.13975 | 0.13975 | 0.3624 | [0.21896, 5.0999] | 6.73411 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.13793 | 0.41379 | 4.13793 | 4.06467 | 4.13793 | 4.13793 | -9.4698e-10 |
| 14C | 118.31236 | 23.66247 | 118.31236 | 118.10638 | 118.31236 | 118.31236 | 6.9177e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.94464 |
| Relative L1 at L1 optimum (%) | 1.4782e-07 |
| Relative L1 at chi-square optimum (%) | 2.6135e-07 |
| Published chi-square | 0.03142 |
| Chi-square at L1 optimum | 4.8751e-17 |
| Chi-square at chi-square optimum | 1.4073e-16 |
| L1 optimum distance from published point | 0.00517 |
| Chi-square optimum distance from published point | 0.00517 |
| Distance between deterministic optima | 2.7448e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.04313 |
| Minimum bulk ESS | 106.72174 |
| Minimum tail ESS | 231.72461 |
| Mean acceptance rate | 0.2608 |
| Minimum sampled relative L1 (%) | 0.33902 |
| Maximum absolute parameter correlation | 0.60107 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 39.70809 | [27.46887, 64.7148] | 0.469 |
| std | 37.48107 | [20.38037, 169.47981] | 1.989 |
| p10 | 10.21242 | [1.85637, 17.38502] | 0.76028 |
| p25 | 15.34063 | [3.6461, 25.92928] | 0.72628 |
| p50 | 23.87687 | [9.45414, 41.753] | 0.67636 |
| p75 | 38.55346 | [29.56208, 68.33227] | 0.50281 |
| p90 | 84.20111 | [51.86396, 121.23071] | 0.41191 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
