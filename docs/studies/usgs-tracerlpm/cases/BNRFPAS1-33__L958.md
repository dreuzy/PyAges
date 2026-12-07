:orphan:

# BNRFPAS1-33__L958

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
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
| c2__mean_age | [0.01, 2.3167e+05] | 77224 | 1.6008e+05 | 1.8534e+05 | 1.4271e+05 | [78312, 2.0781e+05] | 0.45369 |
| fraction_component_1 | [0, 1] | 0.10043 | 0.09135 | 0.1004 | 0.04848 | [0.04729, 0.05128] | 0.0411 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.05956 | 0.0106 | 1.05461 | 1.05476 | 0.95944 | 1.0544 | -9.44891 |
| 14C | 3.08787 | 0.15439 | 3.39892 | 3.41109 | 3.08787 | 3.40963 | 4.6022e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 10.92028 |
| Relative L1 at L1 optimum (%) | 9.44891 |
| Relative L1 at chi-square optimum (%) | 10.90715 |
| Published chi-square | 4.58775 |
| Chi-square at L1 optimum | 89.28186 |
| Chi-square at chi-square optimum | 4.58034 |
| L1 optimum distance from published point | 0.25298 |
| Chi-square optimum distance from published point | 0.32998 |
| Distance between deterministic optima | 0.07735 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00425 |
| Minimum bulk ESS | 1674.7613 |
| Minimum tail ESS | 1639.19598 |
| Mean acceptance rate | 0.00053333 |
| Minimum sampled relative L1 (%) | 52.55773 |
| Maximum absolute parameter correlation | 0.06961 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1.3577e+05 | [74405, 1.9771e+05] | 0.45411 |
| std | 36467 | [20019, 53282] | 0.45608 |
| p10 | 1.1267e+05 | [61732, 1.6408e+05] | 0.45417 |
| p25 | 1.2622e+05 | [69218, 1.8387e+05] | 0.45415 |
| p50 | 1.4001e+05 | [76827, 2.0391e+05] | 0.45383 |
| p75 | 1.5452e+05 | [84794, 2.2502e+05] | 0.45377 |
| p90 | 1.6857e+05 | [92506, 2.4551e+05] | 0.45384 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
