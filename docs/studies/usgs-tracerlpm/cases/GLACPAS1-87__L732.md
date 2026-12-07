:orphan:

# GLACPAS1-87__L732

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 199.71561] | 66.57187 | 66.75984 | 1.12844 | 11.70667 | [8.01163, 13.1513] | 0.21952 |
| c2__mean_age | [0.01, 50479] | 16826 | 12452 | 2036.96052 | 6687.46939 | [3322.48591, 20864] | 1.31153 |
| fraction_component_1 | [0, 1] | 0.84259 | 0.82154 | 0.51428 | 0.68334 | [0.57522, 0.79502] | 0.16083 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.08 | 0.616 | 3.1176 | 3.26426 | 3.08 | 3.72089 | -1.332e-08 |
| SF6 | 4.31432 | 0.43143 | 0.0163 | 0.01714 | 0.01626 | 4.02359 | -9.9623 |
| 14C | 88.8 | 8.88 | 88.87474 | 89.16142 | 88.8 | 88.80003 | 1.3219e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 105.99221 |
| Relative L1 at L1 optimum (%) | 99.62301 |
| Relative L1 at chi-square optimum (%) | 27.5467 |
| Published chi-square | 99.29795 |
| Chi-square at L1 optimum | 99.24745 |
| Chi-square at chi-square optimum | 1.53653 |
| L1 optimum distance from published point | 0.05149 |
| Chi-square optimum distance from published point | 0.31676 |
| Distance between deterministic optima | 0.28576 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01847 |
| Minimum bulk ESS | 370.36233 |
| Minimum tail ESS | 341.93306 |
| Mean acceptance rate | 0.0274 |
| Minimum sampled relative L1 (%) | 24.68919 |
| Maximum absolute parameter correlation | 0.72483 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2127.71903 | [1350.54725, 4370.49885] | 0.70967 |
| std | 3150.92106 | [1639.38164, 8653.94058] | 1.1131 |
| p10 | 9.97796 | [6.94816, 11.12976] | 0.20954 |
| p25 | 11.01059 | [7.74995, 12.25822] | 0.20472 |
| p50 | 12.61183 | [9.99593, 14.09018] | 0.16232 |
| p75 | 4093.50184 | [15.42347, 7073.96704] | 0.86216 |
| p90 | 7101.33038 | [3593.13504, 20708] | 1.20506 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
