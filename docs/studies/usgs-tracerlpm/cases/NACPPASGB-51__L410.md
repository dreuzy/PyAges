:orphan:

# NACPPASGB-51__L410

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | NACPPASG |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.5795 | 8.5801 | 8.57463 | 8.33316 | [7.44484, 8.93383] | 0.08934 |
| model_parameter_1 | [1e-06, 10] | 0.31541 | 0.32272 | 0.32335 | 0.34752 | [0.28211, 0.49847] | 0.31129 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.5768 | 0.55768 | 5.57777 | 5.56312 | 5.5757 | 5.5775 | -0.00197 |
| 3He(trit) | 4.60864 | 0.38589 | 4.60853 | 4.54089 | 4.60864 | 4.60856 | -1.9408e-08 |
| 14C | 104.72569 | 20.94514 | 105.44835 | 105.22846 | 105.23464 | 105.23112 | 0.0243 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.19552 |
| Relative L1 at L1 optimum (%) | 0.5057 |
| Relative L1 at chi-square optimum (%) | 0.49674 |
| Published chi-square | 0.032 |
| Chi-square at L1 optimum | 0.00059432 |
| Chi-square at chi-square optimum | 0.0005839 |
| L1 optimum distance from published point | 0.00051679 |
| Chi-square optimum distance from published point | 0.00056229 |
| Distance between deterministic optima | 5.8943e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.13903 |
| Minimum bulk ESS | 29.43949 |
| Minimum tail ESS | 52.43173 |
| Mean acceptance rate | 0.44667 |
| Minimum sampled relative L1 (%) | 0.52802 |
| Maximum absolute parameter correlation | 0.48303 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.33316 | [7.44484, 8.93383] | 0.08934 |
| std | 6.99305 | [6.70663, 7.50077] | 0.05678 |
| p10 | 2.48239 | [1.77733, 2.9938] | 0.24502 |
| p25 | 3.77977 | [2.83706, 4.41943] | 0.20932 |
| p50 | 6.23975 | [5.04714, 7.0126] | 0.15749 |
| p75 | 10.52312 | [9.25704, 11.29522] | 0.09684 |
| p90 | 16.74001 | [15.81873, 17.29162] | 0.04399 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
