:orphan:

# NACPPASGB-58__L469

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
| c2__mean_age | [0.01, 1.0328e+05] | 34427 | 34469 | 34469 | 80415 | [62214, 97599] | 0.22001 |
| fraction_component_1 | [0, 1] | 0.06145 | 0.06263 | 0.06263 | 0.03004 | [0.0292, 0.03163] | 0.04052 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.24451 | 0.02445 | 0.24451 | 0.23989 | 0.24451 | 0.24451 | -3.0649e-14 |
| 14C | 3.45955 | 0.69191 | 3.45955 | 3.45722 | 3.45955 | 3.45955 | -3.851e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.9564 |
| Relative L1 at L1 optimum (%) | 3.8351e-13 |
| Relative L1 at chi-square optimum (%) | 1.3028e-10 |
| Published chi-square | 0.0357 |
| Chi-square at L1 optimum | 9.5416e-28 |
| Chi-square at chi-square optimum | 3.4042e-23 |
| L1 optimum distance from published point | 0.00088283 |
| Chi-square optimum distance from published point | 0.00088283 |
| Distance between deterministic optima | 7.4015e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00368 |
| Minimum bulk ESS | 1886.82488 |
| Minimum tail ESS | 1291.87961 |
| Mean acceptance rate | 0.00033333 |
| Minimum sampled relative L1 (%) | 52.6114 |
| Maximum absolute parameter correlation | 0.1631 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 78028 | [60288, 94646] | 0.22016 |
| std | 17767 | [13746, 21644] | 0.22229 |
| p10 | 64845 | [50105, 78661] | 0.22018 |
| p25 | 71648 | [55389, 86913] | 0.21999 |
| p50 | 79192 | [61258, 96089] | 0.21992 |
| p75 | 87273 | [67519, 1.0591e+05] | 0.21992 |
| p90 | 95150 | [73613, 1.1547e+05] | 0.21995 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
