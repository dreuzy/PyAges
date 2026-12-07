:orphan:

# OZRKPAS1-38__L191

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| c2__mean_age | [0.01, 1.3119e+05] | 43731 | 43144 | 43144 | 43190 | [42100, 44697] | 0.03007 |
| fraction_component_1 | [0, 1] | 0.02777 | 0.02745 | 0.02745 | 0.0275 | [0.02674, 0.02836] | 0.02951 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.11599 | 0.0116 | 0.11599 | 0.11735 | 0.11599 | 0.11599 | -2.9912e-14 |
| 14C | 3.74998 | 0.66748 | 3.74998 | 3.71462 | 3.74998 | 3.74998 | 1.304e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.11351 |
| Relative L1 at L1 optimum (%) | 2.351e-11 |
| Relative L1 at chi-square optimum (%) | 1.2698e-12 |
| Published chi-square | 0.01651 |
| Chi-square at L1 optimum | 1.7014e-24 |
| Chi-square at chi-square optimum | 3.891e-27 |
| L1 optimum distance from published point | 0.00317 |
| Chi-square optimum distance from published point | 0.00317 |
| Distance between deterministic optima | 3.8236e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00679 |
| Minimum bulk ESS | 1173.46461 |
| Minimum tail ESS | 1514.30259 |
| Mean acceptance rate | 0.0003 |
| Minimum sampled relative L1 (%) | 0.0444 |
| Maximum absolute parameter correlation | 0.42619 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 41996 | [40972, 43419] | 0.02912 |
| std | 9283.25975 | [9007.66536, 9671.6424] | 0.03576 |
| p10 | 34899 | [34048, 36085] | 0.02918 |
| p25 | 38516 | [37548, 39844] | 0.02981 |
| p50 | 42553 | [41482, 44026] | 0.02989 |
| p75 | 46886 | [45707, 48515] | 0.02995 |
| p90 | 51113 | [49826, 52890] | 0.02997 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
