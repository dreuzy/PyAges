:orphan:

# NACPPASGB-39__L462

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | NACPPASG |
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
| c2__mean_age | [0.01, 1.2029e+05] | 40096 | 40037 | 40037 | 89417 | [66196, 1.1307e+05] | 0.26209 |
| fraction_component_1 | [0, 1] | 0.04511 | 0.04528 | 0.04528 | 0.01837 | [0.0179, 0.01924] | 0.03651 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.23511 | 0.02351 | 0.23511 | 0.23421 | 0.23511 | 0.23511 | 5.7846e-14 |
| 14C | 1.90785 | 0.38157 | 1.90785 | 1.89603 | 1.90785 | 1.90785 | 2.8671e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.00426 |
| Relative L1 at L1 optimum (%) | 5.7921e-11 |
| Relative L1 at chi-square optimum (%) | 9.7961e-12 |
| Published chi-square | 0.00244 |
| Chi-square at L1 optimum | 8.2239e-24 |
| Chi-square at chi-square optimum | 9.2805e-25 |
| L1 optimum distance from published point | 0.00037052 |
| Chi-square optimum distance from published point | 0.00037052 |
| Distance between deterministic optima | 4.0224e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00389 |
| Minimum bulk ESS | 1512.22513 |
| Minimum tail ESS | 1751.64386 |
| Mean acceptance rate | 0.00013333 |
| Minimum sampled relative L1 (%) | 59.75133 |
| Maximum absolute parameter correlation | 0.17653 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 87752 | [64926, 1.1102e+05] | 0.26264 |
| std | 17431 | [12806, 21971] | 0.2629 |
| p10 | 72839 | [53894, 92145] | 0.26257 |
| p25 | 79989 | [59188, 1.0116e+05] | 0.26233 |
| p50 | 88245 | [65307, 1.1158e+05] | 0.26218 |
| p75 | 97170 | [71922, 1.2287e+05] | 0.26215 |
| p90 | 1.059e+05 | [78388, 1.3391e+05] | 0.26213 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
