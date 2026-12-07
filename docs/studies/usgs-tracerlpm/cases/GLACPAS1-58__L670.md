:orphan:

# GLACPAS1-58__L670

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| mean_age | [0.01, 100] | 26.61448 | 26.91795 | 26.91795 | 26.90739 | [26.59953, 27.28142] | 0.01267 |
| model_parameter_1 | [1e-06, 16.96436] | 3.19287 | 3.13226 | 3.13226 | 3.13677 | [2.91335, 3.38492] | 0.07517 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.75862 | 0.57586 | 5.75862 | 5.6397 | 5.75862 | 5.75862 | 9.6363e-11 |
| SF6 | 1.98454 | 0.39691 | 1.98454 | 2.02874 | 1.98454 | 1.98454 | 2.1987e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.29229 |
| Relative L1 at L1 optimum (%) | 4.4937e-08 |
| Relative L1 at chi-square optimum (%) | 1.6056e-07 |
| Published chi-square | 0.05505 |
| Chi-square at L1 optimum | 4.8435e-18 |
| Chi-square at chi-square optimum | 6.1808e-17 |
| L1 optimum distance from published point | 0.00331 |
| Chi-square optimum distance from published point | 0.00331 |
| Distance between deterministic optima | 1.7569e-10 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01099 |
| Minimum bulk ESS | 1629.85706 |
| Minimum tail ESS | 1359.14127 |
| Mean acceptance rate | 0.38993 |
| Minimum sampled relative L1 (%) | 0.05004 |
| Maximum absolute parameter correlation | 0.08197 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 26.90739 | [26.59953, 27.28142] | 0.01267 |
| std | 6.50469 | [6.15123, 6.84627] | 0.05343 |
| p10 | 21.09207 | [20.67248, 21.57466] | 0.02139 |
| p25 | 22.28053 | [21.90721, 22.71722] | 0.01818 |
| p50 | 24.91504 | [24.60365, 25.28902] | 0.01375 |
| p75 | 29.40959 | [29.04458, 29.85969] | 0.01386 |
| p90 | 35.3767 | [34.80023, 36.01404] | 0.01716 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
