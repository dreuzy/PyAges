:orphan:

# GLACPAS1-07__L685

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-DM-DM |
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
| c1__model_parameter_1 | [1e-06, 10] | 0.17041 | 0.19853 | 0.19843 | 3.50988 | [0.65025, 7.96545] | 1.04209 |
| fraction_component_1 | [0, 1] | 0.70906 | 0.68144 | 0.65874 | 0.67204 | [0.64003, 0.69095] | 0.03789 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.7931 | 0.67931 | 7.74765 | 7.81078 | 7.50576 | 7.25567 | 1.04909 |
| SF6 | 7.17662 | 1.43532 | 5.70663 | 5.76129 | 5.5369 | 5.35241 | -1.1424 |
| 14C | 70 | 7 | 72.63207 | 72.51637 | 70 | 67.93139 | -4.7249e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 38.29718 |
| Relative L1 at L1 optimum (%) | 33.33894 |
| Relative L1 at chi-square optimum (%) | 35.18324 |
| Published chi-square | 3.34586 |
| Chi-square at L1 optimum | 2.40567 |
| Chi-square at chi-square optimum | 2.16628 |
| L1 optimum distance from published point | 0.01963 |
| Chi-square optimum distance from published point | 0.03564 |
| Distance between deterministic optima | 0.01606 |
| Classification | dépendance modérée à la fonction objectif |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01633 |
| Minimum bulk ESS | 236.65038 |
| Minimum tail ESS | 676.48881 |
| Mean acceptance rate | 0.75257 |
| Minimum sampled relative L1 (%) | 33.37487 |
| Maximum absolute parameter correlation | 0.01444 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8199.66721 | [7726.90788, 8999.90138] | 0.07762 |
| std | 11910 | [11718, 12185] | 0.01962 |
| p10 | 0.06221 | [0.02892, 0.24149] | 1.70838 |
| p25 | 0.14768 | [0.07259, 0.45761] | 1.30359 |
| p50 | 0.74689 | [0.43352, 1.20407] | 0.51584 |
| p75 | 22383 | [21884, 23040] | 0.02581 |
| p90 | 26600 | [26404, 26899] | 0.0093 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
