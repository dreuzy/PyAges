:orphan:

# CACBPAS1-06__L982

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | CACBPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 32.8187 | 32.81869 | 32.79036 | 33.14029 | [32.24787, 59.0128] | 0.40381 |
| model_parameter_1 | [1e-06, 10] | 0.00355 | 0.00359 | 0.0035 | 0.00472 | [0.0015, 0.16841] | 17.69601 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.41693 | 0.03417 | 3.41703 | 3.40278 | 3.41693 | 3.41704 | -3.5192e-07 |
| 3He(trit) | 15.88 | 1.17 | 15.92105 | 15.85538 | 15.89322 | 15.92431 | 0.0113 |
| 14C | 96.78542 | 4.83927 | 94.67721 | 94.77719 | 94.80786 | 94.81985 | -0.40865 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.64403 |
| Relative L1 at L1 optimum (%) | 2.1265 |
| Relative L1 at chi-square optimum (%) | 2.3132 |
| Published chi-square | 0.34408 |
| Chi-square at L1 optimum | 0.16712 |
| Chi-square at chi-square optimum | 0.16642 |
| L1 optimum distance from published point | 3.2696e-06 |
| Chi-square optimum distance from published point | 0.00020045 |
| Distance between deterministic optima | 0.0002005 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.52966 |
| Minimum bulk ESS | 10.73071 |
| Minimum tail ESS | 54.42536 |
| Mean acceptance rate | 0.01797 |
| Minimum sampled relative L1 (%) | 1.9496 |
| Maximum absolute parameter correlation | 0.98331 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 33.14029 | [32.24787, 59.0128] | 0.40381 |
| std | 3.21321 | [1.76023, 34.18983] | 5.04629 |
| p10 | 29.11851 | [25.51277, 30.01311] | 0.07728 |
| p25 | 31.00256 | [30.86127, 35.04613] | 0.06749 |
| p50 | 32.9778 | [32.1958, 50.79179] | 0.28195 |
| p75 | 35.22557 | [33.34885, 73.74064] | 0.57333 |
| p90 | 37.38251 | [34.47366, 103.17459] | 0.91889 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
