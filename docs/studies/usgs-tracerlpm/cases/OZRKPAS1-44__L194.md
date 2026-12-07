:orphan:

# OZRKPAS1-44__L194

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
| c2__mean_age | [0.01, 1.0361e+05] | 34536 | 34218 | 34218 | 34318 | [33346, 35674] | 0.03392 |
| fraction_component_1 | [0, 1] | 0.06305 | 0.06223 | 0.06223 | 0.06237 | [0.06057, 0.06421] | 0.02915 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.26332 | 0.02633 | 0.26332 | 0.26676 | 0.26332 | 0.26332 | 1.1805e-13 |
| 14C | 8.96145 | 1.67804 | 8.96145 | 8.94816 | 8.96145 | 8.96145 | -1.0067e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.45295 |
| Relative L1 at L1 optimum (%) | 2.0031e-11 |
| Relative L1 at chi-square optimum (%) | 2.1804e-13 |
| Published chi-square | 0.01708 |
| Chi-square at L1 optimum | 1.0274e-24 |
| Chi-square at chi-square optimum | 1.3559e-28 |
| L1 optimum distance from published point | 0.00224 |
| Chi-square optimum distance from published point | 0.00224 |
| Distance between deterministic optima | 4.0424e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01176 |
| Minimum bulk ESS | 1443.64509 |
| Minimum tail ESS | 1400.80971 |
| Mean acceptance rate | 0.0014 |
| Minimum sampled relative L1 (%) | 0.13446 |
| Maximum absolute parameter correlation | 0.57498 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 32181 | [31295, 33409] | 0.03285 |
| std | 9540.28965 | [9186.25391, 9988.47196] | 0.04204 |
| p10 | 26578 | [25851, 27546] | 0.0319 |
| p25 | 30177 | [29338, 31365] | 0.03358 |
| p50 | 33579 | [32637, 34899] | 0.03368 |
| p75 | 37101 | [36054, 38564] | 0.03383 |
| p90 | 40494 | [39350, 42092] | 0.03386 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
