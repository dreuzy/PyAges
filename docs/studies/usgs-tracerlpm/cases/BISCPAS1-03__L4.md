:orphan:

# BISCPAS1-03__L4

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 21.44575 | 21.44579 | 21.50252 | 21.69748 | [21.12749, 22.20861] | 0.02491 |
| model_parameter_1 | [1e-06, 10] | 0.05808 | 0.05995 | 0.06006 | 0.05806 | [0.0518, 0.06692] | 0.13016 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.18495 | 0.1185 | 1.18187 | 1.16447 | 1.16981 | 1.17042 | -0.12783 |
| 3He(trit) | 3.635 | 0.727 | 3.64259 | 3.5603 | 3.635 | 3.66952 | -2.1591e-07 |
| SF6 | 3.55947 | 0.71189 | 3.57348 | 3.63806 | 3.64248 | 3.63157 | 0.11661 |
| 14C | 61.80377 | 12.36075 | 61.54953 | 61.4093 | 61.4247 | 61.45342 | -0.03067 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.62946 |
| Relative L1 at L1 optimum (%) | 4.22379 |
| Relative L1 at chi-square optimum (%) | 4.76838 |
| Published chi-square | 0.05363 |
| Chi-square at L1 optimum | 0.03088 |
| Chi-square at chi-square optimum | 0.02835 |
| L1 optimum distance from published point | 0.00013268 |
| Chi-square optimum distance from published point | 0.00042535 |
| Distance between deterministic optima | 0.00040124 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.21857 |
| Minimum bulk ESS | 24.25357 |
| Minimum tail ESS | 8.86572 |
| Mean acceptance rate | 0.60113 |
| Minimum sampled relative L1 (%) | 2.68043 |
| Maximum absolute parameter correlation | 0.97045 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21.69748 | [21.12749, 22.20861] | 0.02491 |
| std | 7.37588 | [7.08132, 7.71178] | 0.04274 |
| p10 | 13.38002 | [12.49876, 14.01536] | 0.05667 |
| p25 | 16.34692 | [15.46922, 16.93826] | 0.04493 |
| p50 | 20.47334 | [19.6706, 20.98424] | 0.03208 |
| p75 | 25.71181 | [25.195, 26.16929] | 0.01895 |
| p90 | 31.43111 | [31.10318, 31.83557] | 0.01165 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
