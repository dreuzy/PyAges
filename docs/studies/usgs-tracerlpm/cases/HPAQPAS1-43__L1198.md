:orphan:

# HPAQPAS1-43__L1198

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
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
| c2__mean_age | [0.01, 353.12654] | 117.70885 | 118.86464 | 118.85648 | 197.12596 | [113.14137, 306.2651] | 0.48985 |
| fraction_component_1 | [0, 1] | 0.02433 | 0.02418 | 0.02418 | 0.02476 | [0.02351, 0.02554] | 0.04098 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.55486 | 0.02774 | 0.55487 | 0.5592 | 0.55486 | 0.55488 | 6.3836e-10 |
| 14C | 70.51491 | 7.05149 | 69.03658 | 69.04798 | 69.045 | 69.04501 | -0.20845 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.86189 |
| Relative L1 at L1 optimum (%) | 2.08455 |
| Relative L1 at chi-square optimum (%) | 2.08773 |
| Published chi-square | 0.06771 |
| Chi-square at L1 optimum | 0.04345 |
| Chi-square at chi-square optimum | 0.04345 |
| L1 optimum distance from published point | 0.00232 |
| Chi-square optimum distance from published point | 0.0023 |
| Distance between deterministic optima | 1.6355e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00366 |
| Minimum bulk ESS | 1160.19147 |
| Minimum tail ESS | 999.5619 |
| Mean acceptance rate | 0.14363 |
| Minimum sampled relative L1 (%) | 2.11705 |
| Maximum absolute parameter correlation | 0.37828 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 193.70008 | [111.78328, 299.88672] | 0.48555 |
| std | 34.98276 | [18.01148, 57.88401] | 0.56989 |
| p10 | 159.73689 | [91.71782, 247.93121] | 0.48897 |
| p25 | 175.94859 | [100.99113, 273.27736] | 0.48959 |
| p50 | 194.29977 | [111.52388, 301.85426] | 0.48979 |
| p75 | 214.05429 | [122.86061, 332.5543] | 0.48981 |
| p90 | 233.33657 | [133.92708, 362.5164] | 0.48983 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
