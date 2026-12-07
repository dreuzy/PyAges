:orphan:

# GLACPAS1-32__L660

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 6.26084 | 6.42199 | 6.43709 | 4.27025 | [4.15798, 4.69028] | 0.06233 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 7.25392 | 0.72539 | 7.85962 | 7.9837 | 7.84382 | 7.83131 | 0.81322 |
| 3He(trit) | 2.58595 | 0.51719 | 3.2994 | 3.34479 | 3.38997 | 3.39447 | 1.55459 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 39.40534 |
| Relative L1 at L1 optimum (%) | 39.22413 |
| Relative L1 at chi-square optimum (%) | 39.22571 |
| Published chi-square | 3.16494 |
| Chi-square at L1 optimum | 3.0781 |
| Chi-square at chi-square optimum | 3.07748 |
| L1 optimum distance from published point | 0.00161 |
| Chi-square optimum distance from published point | 0.00176 |
| Distance between deterministic optima | 0.00015102 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00172 |
| Minimum bulk ESS | 2685.42355 |
| Minimum tail ESS | 3553.77627 |
| Mean acceptance rate | 0.3528 |
| Minimum sampled relative L1 (%) | 32.75519 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4.27025 | [4.15798, 4.69028] | 0.06233 |
| std | 0.40955 | [0.39878, 0.44984] | 0.06233 |
| p10 | 3.73245 | [3.63432, 4.09959] | 0.06233 |
| p25 | 3.91126 | [3.80842, 4.29598] | 0.06233 |
| p50 | 4.23899 | [4.12754, 4.65595] | 0.06233 |
| p75 | 4.61303 | [4.49174, 5.06678] | 0.06233 |
| p90 | 4.86572 | [4.73779, 5.34432] | 0.06233 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
