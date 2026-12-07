:orphan:

# METXPAS1-44__L362

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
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
| c2__mean_age | [0.01, 58936] | 19645 | 19652 | 19652 | 22807 | [22346, 23257] | 0.01998 |
| fraction_component_1 | [0, 1] | 0.04463 | 0.04589 | 0.04589 | 0.04588 | [0.0446, 0.04731] | 0.02947 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.17555 | 0.01755 | 0.17555 | 0.17073 | 0.17555 | 0.17555 | -7.5892e-14 |
| 14C | 14.09489 | 1.40949 | 14.09489 | 14.09287 | 14.09489 | 14.09489 | -1.5271e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.7568 |
| Relative L1 at L1 optimum (%) | 1.5347e-10 |
| Relative L1 at chi-square optimum (%) | 4.4403e-12 |
| Published chi-square | 0.07521 |
| Chi-square at L1 optimum | 2.332e-22 |
| Chi-square at chi-square optimum | 1.4522e-25 |
| L1 optimum distance from published point | 0.00089412 |
| Chi-square optimum distance from published point | 0.00089412 |
| Distance between deterministic optima | 1.935e-13 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00607 |
| Minimum bulk ESS | 1535.80748 |
| Minimum tail ESS | 1344.02926 |
| Mean acceptance rate | 0.00056667 |
| Minimum sampled relative L1 (%) | 0.1902 |
| Maximum absolute parameter correlation | 0.29519 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21757 | [21330, 22182] | 0.01959 |
| std | 5715.21959 | [5571.96945, 5868.00674] | 0.0259 |
| p10 | 18069 | [17715, 18420] | 0.0195 |
| p25 | 20193 | [19793, 20588] | 0.0197 |
| p50 | 22389 | [21941, 22831] | 0.01988 |
| p75 | 24704 | [24210, 25191] | 0.01986 |
| p90 | 26949 | [26408, 27481] | 0.01991 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
