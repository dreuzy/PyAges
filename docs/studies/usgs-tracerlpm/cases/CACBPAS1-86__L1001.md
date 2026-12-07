:orphan:

# CACBPAS1-86__L1001

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CACBPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 133.28574] | 44.42858 | 44.43243 | 44.43243 | 44.43417 | [44.31883, 44.55427] | 0.00265 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.9688 | 0.01969 | 1.96879 | 1.97071 | 1.9688 | 1.9688 | 1.0862e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.09674 |
| Relative L1 at L1 optimum (%) | 1.0862e-10 |
| Relative L1 at chi-square optimum (%) | 1.8474e-11 |
| Published chi-square | 0.00936 |
| Chi-square at L1 optimum | 1.1798e-20 |
| Chi-square at chi-square optimum | 3.4127e-22 |
| L1 optimum distance from published point | 2.8889e-05 |
| Chi-square optimum distance from published point | 2.8889e-05 |
| Distance between deterministic optima | 8.7221e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00432 |
| Minimum bulk ESS | 1726.47751 |
| Minimum tail ESS | 953.54112 |
| Mean acceptance rate | 0.10737 |
| Minimum sampled relative L1 (%) | 0.00218 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 44.43417 | [44.31883, 44.55427] | 0.00265 |
| std | 6.28394 | [6.26763, 6.30092] | 0.00265 |
| p10 | 36.72968 | [36.63434, 36.82895] | 0.00265 |
| p25 | 40.00386 | [39.90002, 40.11198] | 0.00265 |
| p50 | 43.99494 | [43.88074, 44.11385] | 0.00265 |
| p75 | 48.38563 | [48.26003, 48.51641] | 0.00265 |
| p90 | 52.70291 | [52.5661, 52.84535] | 0.00265 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
