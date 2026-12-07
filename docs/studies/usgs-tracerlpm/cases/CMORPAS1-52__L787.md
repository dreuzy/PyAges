:orphan:

# CMORPAS1-52__L787

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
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
| c2__mean_age | [0.01, 9083.52355] | 3027.84118 | 3039.4154 | 3041.44746 | 3046.8479 | [2742.84827, 3417.45637] | 0.11071 |
| fraction_component_1 | [0, 1] | 0.04809 | 0.04964 | 0.04988 | 0.04966 | [0.04823, 0.05112] | 0.02914 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.31348 | 0.03135 | 0.30683 | 0.30368 | 0.31348 | 0.31498 | 3.5416e-15 |
| SF6 | 2.57123 | 0.51024 | 0.04739 | 0.04781 | 0.04935 | 0.04958 | -4.94258 |
| 14C | 72.71466 | 7.27147 | 72.71171 | 72.70321 | 72.71466 | 72.71466 | 1.9543e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 101.28181 |
| Relative L1 at L1 optimum (%) | 98.08076 |
| Relative L1 at chi-square optimum (%) | 98.54957 |
| Published chi-square | 24.5567 |
| Chi-square at L1 optimum | 24.42914 |
| Chi-square at chi-square optimum | 24.42685 |
| L1 optimum distance from published point | 0.00142 |
| Chi-square optimum distance from published point | 0.00165 |
| Distance between deterministic optima | 0.0002306 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00917 |
| Minimum bulk ESS | 1935.76396 |
| Minimum tail ESS | 1661.18318 |
| Mean acceptance rate | 0.0064 |
| Minimum sampled relative L1 (%) | 98.15531 |
| Maximum absolute parameter correlation | 0.02429 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2897.18793 | [2609.79058, 3248.98852] | 0.11031 |
| std | 778.28278 | [698.42567, 873.89221] | 0.11273 |
| p10 | 2402.90584 | [2165.02015, 2693.67055] | 0.11 |
| p25 | 2694.51052 | [2424.86939, 3020.85451] | 0.11059 |
| p50 | 2989.0851 | [2691.00816, 3351.92236] | 0.11055 |
| p75 | 3298.75004 | [2969.91541, 3699.50348] | 0.11059 |
| p90 | 3598.82994 | [3240.06298, 4036.28609] | 0.11062 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
