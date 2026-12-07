:orphan:

# HPAQPAS1-08__L1148

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | DM |
| Fit type | median_range |
| Input variant | task_local_uz_overlay |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 5.5693 | 5.53049 | 5.55704 | 5.52992 | [5.33942, 5.73834] | 0.03607 |
| model_parameter_1 | [1e-06, 10] | 0.0042 | 0.00942 | 0.00958 | 0.01211 | [0.00424, 0.03547] | 1.28966 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.66771 | 0.18339 | 3.6667 | 3.61846 | 3.66768 | 3.66653 | -0.00017159 |
| 3He(trit) | 1.34 | 0.31 | 1.34764 | 1.32982 | 1.34 | 1.3475 | -2.4511e-09 |
| SF6 | 4.05196 | 6.12854 | 4.79453 | 7.12871 | 7.1385 | 7.13094 | 0.50364 |
| 14C | 64.26753 | 6.42675 | 64.25298 | 64.24673 | 64.23452 | 64.24537 | -0.00514 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 78.0675 |
| Relative L1 at L1 optimum (%) | 76.22647 |
| Relative L1 at chi-square optimum (%) | 76.61397 |
| Published chi-square | 0.32526 |
| Chi-square at L1 optimum | 0.25367 |
| Chi-square at chi-square optimum | 0.25305 |
| L1 optimum distance from published point | 0.00046012 |
| Chi-square optimum distance from published point | 0.00039064 |
| Distance between deterministic optima | 0.00018813 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01352 |
| Minimum bulk ESS | 848.60757 |
| Minimum tail ESS | 1302.60444 |
| Mean acceptance rate | 0.23343 |
| Minimum sampled relative L1 (%) | 76.29192 |
| Maximum absolute parameter correlation | 0.52915 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5.52992 | [5.33942, 5.73834] | 0.03607 |
| std | 0.87245 | [0.51401, 1.43869] | 0.52994 |
| p10 | 4.50024 | [3.70869, 5.0234] | 0.14607 |
| p25 | 4.93932 | [4.34687, 5.30277] | 0.09676 |
| p50 | 5.45695 | [5.17904, 5.68996] | 0.04681 |
| p75 | 6.09802 | [5.89502, 6.34021] | 0.0365 |
| p90 | 6.72232 | [6.25325, 7.38725] | 0.08435 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
