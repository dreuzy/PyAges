:orphan:

# PDBRPAS1-41__L618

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
| mean_age | [0.01, 100] | 7.90703 | 6.33168 | 6.39488 | 8.19875 | [4.76767, 12.22929] | 0.45505 |
| model_parameter_1 | [1e-06, 10] | 0.001 | 4.55313 | 4.54356 | 6.27038 | [2.81798, 9.06942] | 0.49849 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.29467 | 0.42947 | 3.23599 | 3.15424 | 4.29467 | 4.29035 | 4.6232e-10 |
| 14C | 103.43078 | 20.68616 | 103.43394 | 103.2382 | 101.25455 | 101.2746 | -0.1052 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 26.74078 |
| Relative L1 at L1 optimum (%) | 2.10404 |
| Relative L1 at chi-square optimum (%) | 2.18517 |
| Published chi-square | 7.05155 |
| Chi-square at L1 optimum | 0.01107 |
| Chi-square at chi-square optimum | 0.01097 |
| L1 optimum distance from published point | 0.32208 |
| Chi-square optimum distance from published point | 0.32138 |
| Distance between deterministic optima | 0.00081139 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.02818 |
| Minimum bulk ESS | 369.97498 |
| Minimum tail ESS | 190.98138 |
| Mean acceptance rate | 0.7184 |
| Minimum sampled relative L1 (%) | 2.10991 |
| Maximum absolute parameter correlation | 0.53338 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.19875 | [4.76767, 12.22929] | 0.45505 |
| std | 29.16243 | [11.95588, 49.21034] | 0.63874 |
| p10 | 0.24458 | [0.17541, 0.39874] | 0.45655 |
| p25 | 0.48117 | [0.34756, 0.76767] | 0.43655 |
| p50 | 1.26522 | [0.93023, 1.90714] | 0.38606 |
| p75 | 4.25623 | [3.23754, 6.23361] | 0.35196 |
| p90 | 15.82527 | [10.51304, 22.77853] | 0.38753 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
