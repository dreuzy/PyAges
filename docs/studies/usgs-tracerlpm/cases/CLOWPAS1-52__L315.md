:orphan:

# CLOWPAS1-52__L315

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 261.37656] | 87.12552 | 86.39371 | 86.39371 | 86.37989 | [84.48304, 88.52763] | 0.02341 |
| model_parameter_1 | [1e-06, 10] | 0.47848 | 0.4945 | 0.4945 | 0.49449 | [0.47048, 0.5196] | 0.04966 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.43887 | 0.12194 | 2.43887 | 2.40153 | 2.43887 | 2.43887 | -5.2147e-09 |
| SF6 | 0.18487 | 0.14426 | 0.18487 | 0.19053 | 0.18487 | 0.18487 | 8.2173e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.59332 |
| Relative L1 at L1 optimum (%) | 6.6732e-07 |
| Relative L1 at chi-square optimum (%) | 5.9118e-11 |
| Published chi-square | 0.09532 |
| Chi-square at L1 optimum | 9.4717e-17 |
| Chi-square at chi-square optimum | 5.7159e-25 |
| L1 optimum distance from published point | 0.00228 |
| Chi-square optimum distance from published point | 0.00228 |
| Distance between deterministic optima | 1.6126e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0051 |
| Minimum bulk ESS | 1809.51122 |
| Minimum tail ESS | 2042.77595 |
| Mean acceptance rate | 0.01427 |
| Minimum sampled relative L1 (%) | 0.04972 |
| Maximum absolute parameter correlation | 0.95675 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 86.37989 | [84.48304, 88.52763] | 0.02341 |
| std | 57.81279 | [55.62221, 60.19596] | 0.03956 |
| p10 | 34.67881 | [34.44003, 34.90507] | 0.0067 |
| p25 | 45.21337 | [44.78246, 45.7036] | 0.01019 |
| p50 | 68.64892 | [67.38711, 70.06179] | 0.01948 |
| p75 | 108.71288 | [105.95852, 111.7723] | 0.02674 |
| p90 | 161.70724 | [156.91606, 166.88307] | 0.03082 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
