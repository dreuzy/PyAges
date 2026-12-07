:orphan:

# BISCPAS1-40__L40

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 11.19731 | 14.44249 | 12.54281 | 23.40797 | [14.57898, 30.56771] | 0.34152 |
| model_parameter_1 | [1e-06, 11.1704] | 2.03408 | 3.35278 | 2.52205 | 7.39222 | [3.33084, 10.35413] | 0.47505 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.99687 | 0.19969 | 1.99443 | 1.99056 | 1.99687 | 1.99209 | -2.3146e-10 |
| SF6 | 6.6815 | 1.3363 | 6.67611 | 6.74393 | 6.6815 | 6.69834 | -6.5801e-13 |
| 14C | 105.72434 | 21.14487 | 102.83854 | 102.68143 | 102.47689 | 102.64783 | -0.15358 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.12811 |
| Relative L1 at L1 optimum (%) | 3.07162 |
| Relative L1 at chi-square optimum (%) | 3.40081 |
| Published chi-square | 0.02389 |
| Chi-square at L1 optimum | 0.02359 |
| Chi-square at chi-square optimum | 0.0219 |
| L1 optimum distance from published point | 0.08657 |
| Chi-square optimum distance from published point | 0.03232 |
| Distance between deterministic optima | 0.05428 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01693 |
| Minimum bulk ESS | 308.13041 |
| Minimum tail ESS | 290.98355 |
| Mean acceptance rate | 0.75877 |
| Minimum sampled relative L1 (%) | 3.07425 |
| Maximum absolute parameter correlation | 0.94238 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23.40797 | [14.57898, 30.56771] | 0.34152 |
| std | 90.33027 | [37.75089, 138.29159] | 0.55652 |
| p10 | 0.57824 | [0.50714, 0.7642] | 0.22227 |
| p25 | 1.14814 | [1.01334, 1.47318] | 0.20026 |
| p50 | 3.08509 | [2.76457, 3.70004] | 0.15161 |
| p75 | 10.95803 | [10.13629, 12.09641] | 0.08944 |
| p90 | 43.05247 | [33.37269, 49.8376] | 0.19122 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
