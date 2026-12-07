:orphan:

# BISCPAS1-38__L38

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 3.65182 | 4.02695 | 3.92027 | 17.89214 | [9.43128, 25.12678] | 0.43861 |
| model_parameter_1 | [1e-06, 10] | 0.02717 | 0.05412 | 0.04167 | 6.39922 | [2.38951, 9.21586] | 0.53337 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.03135 | 0.20313 | 2.03134 | 2.04508 | 2.03135 | 2.03135 | -9.8553e-12 |
| 14C | 94.63302 | 18.9266 | 94.63302 | 94.476 | 94.69593 | 94.63301 | 0.00332 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.84168 |
| Relative L1 at L1 optimum (%) | 0.06649 |
| Relative L1 at chi-square optimum (%) | 9.0079e-06 |
| Published chi-square | 0.00464 |
| Chi-square at L1 optimum | 1.1051e-05 |
| Chi-square at chi-square optimum | 1.8089e-13 |
| L1 optimum distance from published point | 0.00327 |
| Chi-square optimum distance from published point | 0.00216 |
| Distance between deterministic optima | 0.00116 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01571 |
| Minimum bulk ESS | 287.43 |
| Minimum tail ESS | 401.88678 |
| Mean acceptance rate | 0.64163 |
| Minimum sampled relative L1 (%) | 0.32639 |
| Maximum absolute parameter correlation | 0.82485 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17.89214 | [9.43128, 25.12678] | 0.43861 |
| std | 63.93177 | [21.13328, 105.6046] | 0.66064 |
| p10 | 0.52502 | [0.40371, 0.77535] | 0.35393 |
| p25 | 1.03478 | [0.79969, 1.46437] | 0.32117 |
| p50 | 2.7404 | [2.13847, 3.51932] | 0.25194 |
| p75 | 9.37379 | [6.98803, 11.38296] | 0.23443 |
| p90 | 34.76765 | [21.28128, 44.25235] | 0.33035 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
