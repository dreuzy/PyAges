:orphan:

# HPAQPAS1-06__L1168

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 842.58407] | 280.86136 | 165.55878 | 124.38444 | 341.63851 | [159.22442, 649.08644] | 0.71693 |
| fraction_component_1 | [0, 1] | 0.47084 | 0.47523 | 0.47559 | 0.48803 | [0.47242, 0.52416] | 0.05301 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.40439 | 0.07022 | 1.41014 | 1.39079 | 1.40439 | 1.40995 | 3.7078e-07 |
| SF6 | 1.96358 | 1.25366 | 1.09283 | 1.11622 | 1.12664 | 1.12749 | -0.66759 |
| 14C | 87.22772 | 8.72277 | 74.21851 | 74.12485 | 74.35744 | 74.44398 | -1.47548 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 59.14383 |
| Relative L1 at L1 optimum (%) | 57.37781 |
| Relative L1 at chi-square optimum (%) | 57.6315 |
| Published chi-square | 2.75082 |
| Chi-square at L1 optimum | 2.62272 |
| Chi-square at chi-square optimum | 2.59892 |
| L1 optimum distance from published point | 0.09681 |
| Chi-square optimum distance from published point | 0.13136 |
| Distance between deterministic optima | 0.03456 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.04282 |
| Minimum bulk ESS | 204.0779 |
| Minimum tail ESS | 496.36858 |
| Mean acceptance rate | 0.44143 |
| Minimum sampled relative L1 (%) | 57.39054 |
| Maximum absolute parameter correlation | 0.03838 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 184.37179 | [93.83138, 341.08958] | 0.67054 |
| std | 161.31863 | [68.50229, 318.08296] | 0.77356 |
| p10 | 22.91927 | [22.75594, 22.99555] | 0.00523 |
| p25 | 25.85492 | [25.5339, 26.01031] | 0.00921 |
| p50 | 166.8396 | [32.63045, 437.7235] | 1.21402 |
| p75 | 338.3337 | [158.27005, 644.44063] | 0.71848 |
| p90 | 380.64396 | [177.88249, 725.72424] | 0.71962 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
