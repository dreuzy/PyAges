:orphan:

# PDBRPAS1-28__L609

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 21.57174 | 12.62793 | 21.6178 | 13.99476 | [12.95976, 63.6787] | 1.81207 |
| model_parameter_1 | [1e-06, 10] | 0.0284 | 1e-06 | 0.03533 | 0.01211 | [0.00112, 6.44685] | 266.0735 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.28527 | 0.22853 | 2.29535 | 2.2629 | 2.38891 | 2.29397 | 0.45353 |
| SF6 | 5.07748 | 4.22578 | 3.05852 | 3.12154 | 5.07433 | 3.13063 | -0.00074593 |
| 14C | 128.52986 | 25.70597 | 113.11597 | 112.86169 | 106.2774 | 113.061 | -0.86565 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 51.69088 |
| Relative L1 at L1 optimum (%) | 21.91041 |
| Relative L1 at chi-square optimum (%) | 50.75874 |
| Published chi-square | 0.59533 |
| Chi-square at L1 optimum | 0.95504 |
| Chi-square at chi-square optimum | 0.57582 |
| L1 optimum distance from published point | 0.06328 |
| Chi-square optimum distance from published point | 0.00058857 |
| Distance between deterministic optima | 0.06362 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.48345 |
| Minimum bulk ESS | 11.28453 |
| Minimum tail ESS | 56.66313 |
| Mean acceptance rate | 0.51423 |
| Minimum sampled relative L1 (%) | 23.26506 |
| Maximum absolute parameter correlation | 0.96154 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13.99476 | [12.95976, 63.6787] | 1.81207 |
| std | 2.11138 | [0.64444, 237.59284] | 56.1121 |
| p10 | 11.21561 | [1.87554, 13.18712] | 0.50428 |
| p25 | 12.18276 | [3.71348, 13.67254] | 0.40874 |
| p50 | 13.35306 | [9.83149, 14.78698] | 0.18556 |
| p75 | 15.24129 | [13.95417, 30.39091] | 0.53922 |
| p90 | 16.79242 | [14.46422, 117.27308] | 3.06117 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
