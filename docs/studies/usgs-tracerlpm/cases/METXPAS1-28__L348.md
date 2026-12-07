:orphan:

# METXPAS1-28__L348

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 95396] | 31799 | 31880 | 31880 | 75354 | [59461, 90373] | 0.20511 |
| fraction_component_1 | [0, 1] | 0.07615 | 0.07887 | 0.07887 | 0.03803 | [0.03693, 0.04] | 0.04037 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.19122 | 0.01912 | 0.19122 | 0.18463 | 0.19122 | 0.19122 | 1.8869e-14 |
| 14C | 4.671 | 0.4671 | 4.671 | 4.66712 | 4.671 | 4.671 | -1.1036e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.53174 |
| Relative L1 at L1 optimum (%) | 1.1055e-10 |
| Relative L1 at chi-square optimum (%) | 2.3322e-11 |
| Published chi-square | 0.119 |
| Chi-square at L1 optimum | 1.218e-22 |
| Chi-square at chi-square optimum | 5.1126e-24 |
| L1 optimum distance from published point | 0.00201 |
| Chi-square optimum distance from published point | 0.00201 |
| Distance between deterministic optima | 8.8179e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00338 |
| Minimum bulk ESS | 1765.47407 |
| Minimum tail ESS | 1694.26024 |
| Mean acceptance rate | 0.00107 |
| Minimum sampled relative L1 (%) | 52.33423 |
| Maximum absolute parameter correlation | 0.20474 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 72528 | [57201, 86926] | 0.20492 |
| std | 17879 | [14041, 21402] | 0.20586 |
| p10 | 60282 | [47543, 72250] | 0.20493 |
| p25 | 66953 | [52823, 80239] | 0.20474 |
| p50 | 74105 | [58471, 88843] | 0.20492 |
| p75 | 81711 | [64474, 97974] | 0.205 |
| p90 | 89107 | [70310, 1.0685e+05] | 0.20503 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
