:orphan:

# NACPPASGA-44__L414

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | NACPPASG |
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
| c1__mean_age | [0.01, 100] | 13.20474 | 12.27755 | 13.61717 | 11.92084 | [7.55089, 13.47197] | 0.24835 |
| fraction_component_1 | [0, 1] | 0.29978 | 0.31413 | 0.30482 | 0.29687 | [0.24692, 0.31982] | 0.12279 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.05956 | 0.05298 | 1.06926 | 1.05987 | 1.14362 | 1.06868 | 1.58663 |
| SF6 | 1.55313 | 0.31063 | 1.40001 | 1.41975 | 1.55313 | 1.41533 | -1.2994e-10 |
| 14C | 94 | 4.7 | 89.71937 | 89.6609 | 89.82893 | 89.87138 | -0.88746 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 13.23285 |
| Relative L1 at L1 optimum (%) | 12.37047 |
| Relative L1 at chi-square optimum (%) | 14.12517 |
| Published chi-square | 1.03673 |
| Chi-square at L1 optimum | 3.30499 |
| Chi-square at chi-square optimum | 0.99806 |
| L1 optimum distance from published point | 0.01208 |
| Chi-square optimum distance from published point | 0.0046 |
| Distance between deterministic optima | 0.01154 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00548 |
| Minimum bulk ESS | 1662.1207 |
| Minimum tail ESS | 2108.56855 |
| Mean acceptance rate | 0.46613 |
| Minimum sampled relative L1 (%) | 12.37249 |
| Maximum absolute parameter correlation | 0.94388 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1058.32526 | [1024.39476, 1131.45783] | 0.05058 |
| std | 702.74064 | [669.23213, 715.1977] | 0.0327 |
| p10 | 11.11147 | [7.22162, 12.48174] | 0.2367 |
| p25 | 14.06666 | [12.512, 1025.12562] | 35.9934 |
| p50 | 1373.05472 | [1359.25382, 1399.11512] | 0.01452 |
| p75 | 1564.82854 | [1557.77679, 1579.04299] | 0.0068 |
| p90 | 1727.06609 | [1721.94645, 1737.52895] | 0.00451 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
