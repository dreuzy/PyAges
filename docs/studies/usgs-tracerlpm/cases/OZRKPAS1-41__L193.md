:orphan:

# OZRKPAS1-41__L193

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
| c2__mean_age | [0.01, 88870] | 29623 | 29498 | 29498 | 29506 | [28931, 30182] | 0.0212 |
| fraction_component_1 | [0, 1] | 0.04728 | 0.04671 | 0.04671 | 0.04668 | [0.04542, 0.04822] | 0.02993 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.19749 | 0.01975 | 0.19749 | 0.19994 | 0.19749 | 0.19749 | 1.827e-14 |
| 14C | 9.34295 | 1.74053 | 9.34295 | 9.33417 | 9.34295 | 9.34295 | 3.572e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.33166 |
| Relative L1 at L1 optimum (%) | 8.4815e-13 |
| Relative L1 at chi-square optimum (%) | 1.9946e-11 |
| Published chi-square | 0.01534 |
| Chi-square at L1 optimum | 1.6098e-27 |
| Chi-square at chi-square optimum | 1.0887e-24 |
| L1 optimum distance from published point | 0.00107 |
| Chi-square optimum distance from published point | 0.00107 |
| Distance between deterministic optima | 2.6574e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00634 |
| Minimum bulk ESS | 1775.90166 |
| Minimum tail ESS | 1647.99068 |
| Mean acceptance rate | 0.00853 |
| Minimum sampled relative L1 (%) | 0.09289 |
| Maximum absolute parameter correlation | 0.44358 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 28129 | [27606, 28749] | 0.02032 |
| std | 7441.80253 | [7242.5892, 7666.42343] | 0.02848 |
| p10 | 23359 | [22927, 23866] | 0.02011 |
| p25 | 26115 | [25618, 26707] | 0.02085 |
| p50 | 28960 | [28403, 29621] | 0.02103 |
| p75 | 31956 | [31339, 32687] | 0.0211 |
| p90 | 34860 | [34185, 35658] | 0.02113 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
