:orphan:

# GLACPAS1-53__L683

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-DM-DM |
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
| c2__mean_age | [0.01, 14711] | 4903.82923 | 5069.65169 | 5069.65169 | 5446.6693 | [3565.19606, 8053.12734] | 0.41199 |
| fraction_component_1 | [0, 1] | 0.74515 | 0.75226 | 0.75226 | 0.75469 | [0.73488, 0.77649] | 0.02757 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.70533 | 0.57053 | 5.70533 | 5.65139 | 5.70533 | 5.70533 | 7.7838e-15 |
| 14C | 98 | 9.8 | 98 | 97.85033 | 98 | 98 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.09817 |
| Relative L1 at L1 optimum (%) | 7.7838e-14 |
| Relative L1 at chi-square optimum (%) | 1.5568e-14 |
| Published chi-square | 0.00917 |
| Chi-square at L1 optimum | 6.0587e-29 |
| Chi-square at chi-square optimum | 2.4235e-30 |
| L1 optimum distance from published point | 0.00942 |
| Chi-square optimum distance from published point | 0.00942 |
| Distance between deterministic optima | 6.3125e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00536 |
| Minimum bulk ESS | 2133.59573 |
| Minimum tail ESS | 2949.7481 |
| Mean acceptance rate | 0.04557 |
| Minimum sampled relative L1 (%) | 0.05563 |
| Maximum absolute parameter correlation | 0.43612 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1340.12529 | [923.17827, 1904.69641] | 0.3662 |
| std | 2367.36338 | [1568.97361, 3435.25366] | 0.39417 |
| p10 | 16.92446 | [16.88282, 16.96379] | 0.00239 |
| p25 | 18.6202 | [18.55264, 18.68461] | 0.00354 |
| p50 | 21.00905 | [20.86027, 21.15598] | 0.00704 |
| p75 | 28.12962 | [25.59624, 3961.57178] | 69.9614 |
| p90 | 5558.01746 | [3663.62986, 8127.8757] | 0.4016 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
