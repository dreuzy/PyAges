:orphan:

# GLACPAS1-44__L666

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 17.73442 | 17.54715 | 17.5505 | 18.44347 | [17.20941, 20.82885] | 0.09812 |
| model_parameter_1 | [1e-06, 10] | 1.46597 | 1.37126 | 1.37235 | 1.66557 | [1.27382, 2.77815] | 0.4516 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.71787 | 0.57179 | 5.71786 | 5.66741 | 5.7181 | 5.71787 | 0.00040346 |
| 3He(trit) | 15.64051 | 3.1281 | 15.64051 | 15.36687 | 15.64051 | 15.64051 | 7.2832e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.63207 |
| Relative L1 at L1 optimum (%) | 0.00403 |
| Relative L1 at chi-square optimum (%) | 2.1116e-06 |
| Published chi-square | 0.01544 |
| Chi-square at L1 optimum | 1.6278e-07 |
| Chi-square at chi-square optimum | 1.4979e-14 |
| L1 optimum distance from published point | 0.00683 |
| Chi-square optimum distance from published point | 0.00675 |
| Distance between deterministic optima | 8.0156e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01258 |
| Minimum bulk ESS | 604.78793 |
| Minimum tail ESS | 939.19404 |
| Mean acceptance rate | 0.1308 |
| Minimum sampled relative L1 (%) | 0.1085 |
| Maximum absolute parameter correlation | 0.95579 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18.44347 | [17.20941, 20.82885] | 0.09812 |
| std | 6.91731 | [5.5065, 7.57422] | 0.14946 |
| p10 | 12.25556 | [10.45535, 15.89299] | 0.22184 |
| p25 | 13.52229 | [11.82977, 16.89479] | 0.18728 |
| p50 | 16.31434 | [14.89757, 19.13735] | 0.12994 |
| p75 | 21.13457 | [20.12229, 22.95951] | 0.06712 |
| p90 | 27.48202 | [26.98987, 28.08156] | 0.01986 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
