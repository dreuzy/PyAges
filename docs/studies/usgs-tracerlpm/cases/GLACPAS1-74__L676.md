:orphan:

# GLACPAS1-74__L676

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 28.69348 | 29.08888 | 65.81394 | 66.67947 | [62.29699, 74.64588] | 0.0926 |
| model_parameter_1 | [1e-06, 10] | 0.03267 | 0.03354 | 0.77442 | 0.78966 | [0.70489, 0.95675] | 0.15947 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.88401 | 0.6884 | 6.88403 | 6.67034 | 6.88401 | 6.88401 | -1.6079e-06 |
| SF6 | 1.68903 | 0.33781 | 1.68903 | 1.73703 | 1.68903 | 1.68903 | -2.6266e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.94583 |
| Relative L1 at L1 optimum (%) | 1.6132e-05 |
| Relative L1 at chi-square optimum (%) | 5.369e-09 |
| Published chi-square | 0.11653 |
| Chi-square at L1 optimum | 2.5854e-12 |
| Chi-square at chi-square optimum | 1.817e-19 |
| L1 optimum distance from published point | 0.0028 |
| Chi-square optimum distance from published point | 0.2677 |
| Distance between deterministic optima | 0.26494 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01078 |
| Minimum bulk ESS | 1544.85983 |
| Minimum tail ESS | 2269.36843 |
| Mean acceptance rate | 0.64327 |
| Minimum sampled relative L1 (%) | 0.06549 |
| Maximum absolute parameter correlation | 0.96846 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 66.67947 | [62.29699, 74.64588] | 0.0926 |
| std | 83.73873 | [74.07962, 103.07884] | 0.17315 |
| p10 | 11.44669 | [10.9862, 11.85498] | 0.03795 |
| p25 | 19.42571 | [18.90494, 19.90122] | 0.02564 |
| p50 | 38.09944 | [36.97697, 39.50528] | 0.03318 |
| p75 | 79.24539 | [75.0471, 85.9771] | 0.06896 |
| p90 | 153.17412 | [140.9251, 175.12891] | 0.11165 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
