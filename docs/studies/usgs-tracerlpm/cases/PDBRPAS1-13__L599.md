:orphan:

# PDBRPAS1-13__L599

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 18.8994 | 17.96091 | 18.38658 | 17.94547 | [17.43014, 18.43069] | 0.02788 |
| model_parameter_1 | [1e-06, 10] | 0.01973 | 0.01951 | 0.01934 | 0.02154 | [0.00945, 0.03756] | 0.6527 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.37304 | 0.4373 | 4.53497 | 4.48163 | 4.54315 | 4.51563 | 0.389 |
| 3He(trit) | 8.06 | 1.612 | 8.74244 | 8.64069 | 8.06 | 8.31786 | -1.3332e-09 |
| 14C | 119.88774 | 23.97755 | 110.80686 | 110.59952 | 109.91915 | 110.22268 | -0.41575 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 17.4352 |
| Relative L1 at L1 optimum (%) | 12.20495 |
| Relative L1 at chi-square optimum (%) | 14.52155 |
| Published chi-square | 0.34148 |
| Chi-square at L1 optimum | 0.32417 |
| Chi-square at chi-square optimum | 0.29438 |
| L1 optimum distance from published point | 0.00664 |
| Chi-square optimum distance from published point | 0.00363 |
| Distance between deterministic optima | 0.00301 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00355 |
| Minimum bulk ESS | 1597.462 |
| Minimum tail ESS | 1537.57372 |
| Mean acceptance rate | 0.0742 |
| Minimum sampled relative L1 (%) | 11.61852 |
| Maximum absolute parameter correlation | 0.52852 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17.94547 | [17.43014, 18.43069] | 0.02788 |
| std | 3.76225 | [2.46409, 4.83153] | 0.31463 |
| p10 | 13.59667 | [11.97917, 15.11323] | 0.11525 |
| p25 | 15.38718 | [14.08652, 16.44851] | 0.07675 |
| p50 | 17.60531 | [16.85603, 18.16326] | 0.03713 |
| p75 | 20.18964 | [19.47531, 20.72425] | 0.03093 |
| p90 | 23.02732 | [21.21881, 24.15861] | 0.06383 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
