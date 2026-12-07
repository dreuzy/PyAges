:orphan:

# CMORPAS1-26__L758

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 8051.7157] | 2683.90523 | 2687.0151 | 2687.0151 | 2686.87243 | [2413.27498, 2986.34459] | 0.10664 |
| fraction_component_1 | [0, 1] | 0.01678 | 0.01753 | 0.01753 | 0.01751 | [0.01697, 0.018] | 0.02933 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.10345 | 0.01034 | 0.09936 | 0.09905 | 0.10345 | 0.10345 | 0 |
| 14C | 51.09611 | 5.10961 | 51.09589 | 51.09353 | 51.09611 | 51.09611 | -9.7342e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.25936 |
| Relative L1 at L1 optimum (%) | 9.7342e-14 |
| Relative L1 at chi-square optimum (%) | 1.2466e-13 |
| Published chi-square | 0.18099 |
| Chi-square at L1 optimum | 9.4755e-29 |
| Chi-square at chi-square optimum | 1.2556e-28 |
| L1 optimum distance from published point | 0.00059374 |
| Chi-square optimum distance from published point | 0.00059374 |
| Distance between deterministic optima | 5.5511e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0035 |
| Minimum bulk ESS | 1677.97027 |
| Minimum tail ESS | 1845.10502 |
| Mean acceptance rate | 0.00377 |
| Minimum sampled relative L1 (%) | 0.1895 |
| Maximum absolute parameter correlation | 0.00409 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2639.40459 | [2370.59486, 2933.21516] | 0.10658 |
| std | 514.03149 | [461.39427, 572.10155] | 0.10769 |
| p10 | 2190.30762 | [1967.34732, 2434.18228] | 0.10657 |
| p25 | 2404.23179 | [2159.64482, 2672.34174] | 0.10662 |
| p50 | 2651.80248 | [2381.90707, 2947.63012] | 0.10667 |
| p75 | 2919.96622 | [2622.723, 3245.59923] | 0.10666 |
| p90 | 3182.27898 | [2858.3058, 3537.10975] | 0.10665 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
