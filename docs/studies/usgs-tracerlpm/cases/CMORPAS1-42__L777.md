:orphan:

# CMORPAS1-42__L777

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1.1671e+05] | 38904 | 38867 | 38867 | 38868 | [38630, 39117] | 0.00627 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 1.62858 | 0.16286 | 1.62858 | 1.62159 | 1.62858 | 1.62858 | -2.0451e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.42914 |
| Relative L1 at L1 optimum (%) | 2.0451e-13 |
| Relative L1 at chi-square optimum (%) | 1.7725e-13 |
| Published chi-square | 0.00184 |
| Chi-square at L1 optimum | 4.1826e-28 |
| Chi-square at chi-square optimum | 3.1416e-28 |
| L1 optimum distance from published point | 0.00031707 |
| Chi-square optimum distance from published point | 0.00031707 |
| Distance between deterministic optima | 3.117e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00105 |
| Minimum bulk ESS | 1349.34107 |
| Minimum tail ESS | 1608.19392 |
| Mean acceptance rate | 0.73013 |
| Minimum sampled relative L1 (%) | 0.00022709 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 38868 | [38630, 39117] | 0.00627 |
| std | 5496.74013 | [5463.0846, 5532.02731] | 0.00627 |
| p10 | 32128 | [31932, 32335] | 0.00627 |
| p25 | 34993 | [34778, 35217] | 0.00627 |
| p50 | 38484 | [38248, 38731] | 0.00627 |
| p75 | 42324 | [42065, 42596] | 0.00627 |
| p90 | 46101 | [45818, 46397] | 0.00627 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
