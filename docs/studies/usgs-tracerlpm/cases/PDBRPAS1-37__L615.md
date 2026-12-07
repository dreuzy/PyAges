:orphan:

# PDBRPAS1-37__L615

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 10.12439 | 10.42635 | 10.13012 | 17.64597 | [11.06203, 24.95447] | 0.39364 |
| model_parameter_1 | [1e-06, 10] | 0.00128 | 2.54662 | 2.3459 | 6.044 | [2.54885, 8.98225] | 0.53221 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.88401 | 0.5884 | 4.49756 | 4.47714 | 5.88401 | 5.87191 | -4.633e-09 |
| 14C | 107.37078 | 21.47416 | 104.85355 | 104.66771 | 103.17485 | 103.22601 | -0.19539 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 26.42767 |
| Relative L1 at L1 optimum (%) | 3.90789 |
| Relative L1 at chi-square optimum (%) | 4.0659 |
| Published chi-square | 5.7328 |
| Chi-square at L1 optimum | 0.03818 |
| Chi-square at chi-square optimum | 0.03768 |
| L1 optimum distance from published point | 0.18 |
| Chi-square optimum distance from published point | 0.16579 |
| Distance between deterministic optima | 0.01435 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01785 |
| Minimum bulk ESS | 347.52215 |
| Minimum tail ESS | 767.38536 |
| Mean acceptance rate | 0.63633 |
| Minimum sampled relative L1 (%) | 3.92866 |
| Maximum absolute parameter correlation | 0.71785 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17.64597 | [11.06203, 24.95447] | 0.39364 |
| std | 61.77511 | [25.9715, 101.54868] | 0.61171 |
| p10 | 0.54033 | [0.41965, 0.80759] | 0.35898 |
| p25 | 1.06394 | [0.83253, 1.52763] | 0.32667 |
| p50 | 2.79026 | [2.23538, 3.7367] | 0.26903 |
| p75 | 9.38543 | [7.73473, 12.14539] | 0.23497 |
| p90 | 34.56959 | [24.95, 45.4335] | 0.29626 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
