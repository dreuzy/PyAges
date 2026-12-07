:orphan:

# OZRKPAS1-48__L196

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 264.39512] | 88.13171 | 211.53636 | 167.62861 | 216.84316 | [165.33126, 253.69142] | 0.20374 |
| model_parameter_1 | [1e-06, 10] | 0.04581 | 0.98047 | 0.5619 | 1.05948 | [0.55637, 1.4821] | 0.43688 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.37618 | 0.23762 | 2.19109 | 2.20856 | 2.37618 | 2.37699 | -1.4177e-08 |
| 14C | 107.40852 | 22.32289 | 102.85987 | 103.01929 | 105.68799 | 105.90138 | -0.07707 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 11.14057 |
| Relative L1 at L1 optimum (%) | 1.60185 |
| Relative L1 at chi-square optimum (%) | 1.43734 |
| Published chi-square | 0.53626 |
| Chi-square at L1 optimum | 0.00594 |
| Chi-square at chi-square optimum | 0.00457 |
| L1 optimum distance from published point | 0.3366 |
| Chi-square optimum distance from published point | 0.21573 |
| Distance between deterministic optima | 0.12111 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.02574 |
| Minimum bulk ESS | 211.03537 |
| Minimum tail ESS | 155.77683 |
| Mean acceptance rate | 0.71233 |
| Minimum sampled relative L1 (%) | 1.41317 |
| Maximum absolute parameter correlation | 0.9435 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 216.84316 | [165.33126, 253.69142] | 0.20374 |
| std | 317.3286 | [174.48996, 434.60734] | 0.40985 |
| p10 | 30.06864 | [26.13779, 36.99112] | 0.18048 |
| p25 | 52.72138 | [47.32635, 60.03452] | 0.12052 |
| p50 | 108.29052 | [101.89729, 111.95844] | 0.04645 |
| p75 | 243.13232 | [204.00575, 265.3007] | 0.12605 |
| p90 | 514.5908 | [360.55085, 613.35159] | 0.24563 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
