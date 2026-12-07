:orphan:

# PDBRPAS1-36__L633

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 14.38609 | 12.95314 | 13.40869 | 37.10371 | [13.10392, 44.88082] | 0.42822 |
| c2__mean_age | [0.01, 149.77289] | 49.9243 | 44.88918 | 41.08309 | 17.44811 | [12.41478, 43.20619] | 0.88237 |
| fraction_component_1 | [0, 1] | 0.90096 | 0.86138 | 0.76443 | 0.47848 | [0.13343, 0.83177] | 0.72974 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.84639 | 0.48464 | 4.83257 | 4.76793 | 4.96089 | 4.84639 | 0.23626 |
| 3He(trit) | 27.29 | 5.458 | 27.55905 | 27.31419 | 27.29 | 27.29 | 9.5073e-08 |
| 14C | 114.9193 | 22.98386 | 110.94431 | 110.81341 | 111.88257 | 114.9193 | -0.13212 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.28047 |
| Relative L1 at L1 optimum (%) | 5.00506 |
| Relative L1 at chi-square optimum (%) | 1.6007e-10 |
| Published chi-square | 0.05814 |
| Chi-square at L1 optimum | 0.07327 |
| Chi-square at chi-square optimum | 4.7635e-23 |
| L1 optimum distance from published point | 0.0311 |
| Chi-square optimum distance from published point | 0.08606 |
| Distance between deterministic optima | 0.05793 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.10704 |
| Minimum bulk ESS | 44.0768 |
| Minimum tail ESS | 92.82574 |
| Mean acceptance rate | 0.05653 |
| Minimum sampled relative L1 (%) | 0.55703 |
| Maximum absolute parameter correlation | 0.91736 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20.41617 | [18.47147, 23.89937] | 0.13293 |
| std | 11.64494 | [10.27465, 13.40962] | 0.13461 |
| p10 | 11.79114 | [9.9481, 14.35964] | 0.18707 |
| p25 | 13.01061 | [11.16097, 15.87762] | 0.18126 |
| p50 | 15.10359 | [13.37118, 19.18894] | 0.1926 |
| p75 | 19.48822 | [16.20683, 36.42399] | 0.5187 |
| p90 | 41.47965 | [39.76533, 41.87232] | 0.0254 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
