:orphan:

# GLACPAS1-51__L669

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 13.34291 | 13.29125 | 13.29125 | 28.11639 | [12.66555, 41.1001] | 0.50566 |
| model_parameter_1 | [1e-06, 10] | 0.36714 | 0.38706 | 0.38706 | 6.41016 | [0.38334, 9.48211] | 0.70971 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.15047 | 0.51505 | 5.15046 | 5.11444 | 5.15047 | 5.15047 | -3.2907e-08 |
| 3He(trit) | 10.82475 | 2.16495 | 10.82475 | 10.67545 | 10.82475 | 10.82475 | -1.4193e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.07882 |
| Relative L1 at L1 optimum (%) | 3.5746e-07 |
| Relative L1 at chi-square optimum (%) | 2.3601e-07 |
| Published chi-square | 0.00965 |
| Chi-square at L1 optimum | 1.0849e-15 |
| Chi-square at chi-square optimum | 1.1341e-16 |
| L1 optimum distance from published point | 0.00146 |
| Chi-square optimum distance from published point | 0.00146 |
| Distance between deterministic optima | 8.5537e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.15458 |
| Minimum bulk ESS | 26.49798 |
| Minimum tail ESS | 63.61963 |
| Mean acceptance rate | 0.62817 |
| Minimum sampled relative L1 (%) | 0.3623 |
| Maximum absolute parameter correlation | 0.97825 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 28.11639 | [12.66555, 41.1001] | 0.50566 |
| std | 101.28552 | [11.67675, 179.03674] | 0.82618 |
| p10 | 0.8434 | [0.74785, 3.76527] | 1.78883 |
| p25 | 1.67231 | [1.48565, 5.77206] | 1.28158 |
| p50 | 4.52178 | [4.00883, 9.73517] | 0.6332 |
| p75 | 15.79356 | [14.3505, 17.2118] | 0.09058 |
| p90 | 54.66507 | [27.05748, 68.94302] | 0.38311 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
