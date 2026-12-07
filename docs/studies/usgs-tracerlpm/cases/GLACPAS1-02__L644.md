:orphan:

# GLACPAS1-02__L644

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 12.83074 | 12.83101 | 12.7367 | 12.65977 | [11.94744, 13.23933] | 0.05102 |
| model_parameter_1 | [1e-06, 10] | 0.26089 | 0.26704 | 0.2735 | 0.27817 | [0.24335, 0.33522] | 0.16514 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.67 | 0.567 | 5.67 | 5.62377 | 5.64618 | 5.67 | -0.042 |
| 3He(trit) | 12.09766 | 2.41953 | 12.09766 | 11.87414 | 12.09766 | 12.09766 | -1.7761e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.66307 |
| Relative L1 at L1 optimum (%) | 0.42002 |
| Relative L1 at chi-square optimum (%) | 1.9509e-06 |
| Published chi-square | 0.01518 |
| Chi-square at L1 optimum | 0.00176 |
| Chi-square at chi-square optimum | 3.1295e-14 |
| L1 optimum distance from published point | 0.00043498 |
| Chi-square optimum distance from published point | 0.00111 |
| Distance between deterministic optima | 0.00080835 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 3000 |
| Retained draws represented here | 14406 |
| Maximum R-hat | 1.00605 |
| Minimum bulk ESS | 819.5397 |
| Minimum tail ESS | 1240.82613 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.0441 |
| Maximum absolute parameter correlation | 0.20829 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 12.65977 | [11.94744, 13.23933] | 0.05102 |
| std | 9.45755 | [9.17099, 9.81848] | 0.03423 |
| p10 | 4.26528 | [3.64609, 4.77903] | 0.13281 |
| p25 | 6.28909 | [5.50966, 6.91811] | 0.11198 |
| p50 | 9.95956 | [9.02733, 10.68784] | 0.08336 |
| p75 | 16.00224 | [15.09485, 16.73125] | 0.05113 |
| p90 | 24.3679 | [23.74812, 24.89676] | 0.02357 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
