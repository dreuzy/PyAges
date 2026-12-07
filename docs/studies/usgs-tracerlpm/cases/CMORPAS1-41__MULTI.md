:orphan:

# CMORPAS1-41__MULTI

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C+3H |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 24.09136 | 23.57814 | 23.58922 | 91.00174 | [24.34203, 98.17698] | 0.40568 |
| model_parameter_1 | [1e-06, 10] | 0.00105 | 0.0002862 | 0.00029197 | 0.08125 | [0.00086594, 0.11744] | 0.71739 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.68652 | 0.46865 | 4.72546 | 4.7134 | 4.68652 | 4.6835 | -4.1896e-08 |
| 14C | 79.89581 | 7.98958 | 80.04641 | 80.01032 | 79.56077 | 79.56904 | -0.04193 |
| 3H | 4.68652 | 0.23433 | 4.81129 | 4.79501 | 4.68652 | 4.68683 | -7.6994e-06 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.03177 |
| Relative L1 at L1 optimum (%) | 0.41939 |
| Relative L1 at chi-square optimum (%) | 0.48012 |
| Published chi-square | 0.21784 |
| Chi-square at L1 optimum | 0.00176 |
| Chi-square at chi-square optimum | 0.00172 |
| L1 optimum distance from published point | 0.00363 |
| Chi-square optimum distance from published point | 0.00355 |
| Distance between deterministic optima | 7.8398e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.25828 |
| Minimum bulk ESS | 17.20254 |
| Minimum tail ESS | 56.55932 |
| Mean acceptance rate | 0.03633 |
| Minimum sampled relative L1 (%) | 0.7505 |
| Maximum absolute parameter correlation | 0.94469 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 91.00174 | [24.34203, 98.17698] | 0.40568 |
| std | 36.71891 | [1.02045, 47.61726] | 0.63451 |
| p10 | 49.37662 | [23.07152, 52.15355] | 0.29449 |
| p25 | 64.25988 | [23.59496, 64.69457] | 0.31979 |
| p50 | 84.23487 | [24.30294, 87.93219] | 0.37769 |
| p75 | 109.94769 | [25.13206, 120.9405] | 0.4357 |
| p90 | 139.49028 | [25.98973, 160.55608] | 0.48235 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
