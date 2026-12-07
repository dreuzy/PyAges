:orphan:

# GLACPAS1-03__L645

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 11.40462 | 22.73392 | 22.73392 | 22.37232 | [11.06353, 88.72979] | 1.73577 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.02 | 0.502 | 5.02 | 4.99754 | 5.02 | 5.02 | -1.2597e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.44743 |
| Relative L1 at L1 optimum (%) | 1.2597e-11 |
| Relative L1 at chi-square optimum (%) | 3.0078e-13 |
| Published chi-square | 0.002 |
| Chi-square at L1 optimum | 1.5869e-24 |
| Chi-square at chi-square optimum | 9.0467e-28 |
| L1 optimum distance from published point | 0.1133 |
| Chi-square optimum distance from published point | 0.1133 |
| Distance between deterministic optima | 2.0217e-14 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01277 |
| Minimum bulk ESS | 684.51675 |
| Minimum tail ESS | 1784.9477 |
| Mean acceptance rate | 0.39083 |
| Minimum sampled relative L1 (%) | 0.00378 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 22.37232 | [11.06353, 88.72979] | 1.73577 |
| std | 8.37096 | [4.13959, 33.19965] | 1.73577 |
| p10 | 13.14311 | [6.49951, 52.12625] | 1.73577 |
| p25 | 16.34725 | [8.08402, 64.83406] | 1.73577 |
| p50 | 20.92246 | [10.34655, 82.97957] | 1.73577 |
| p75 | 26.81248 | [13.25927, 106.33969] | 1.73577 |
| p90 | 33.45636 | [16.54479, 132.68966] | 1.73577 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
