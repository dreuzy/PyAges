:orphan:

# BISCPAS1-22__L22

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 14.41984 | 15.10994 | 14.43176 | 14.73335 | [13.57176, 15.26072] | 0.05732 |
| model_parameter_1 | [1e-06, 10] | 0.07136 | 0.06386 | 0.07596 | 0.07157 | [0.05281, 0.11137] | 0.40912 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.27586 | 0.12759 | 1.31642 | 1.30932 | 1.27586 | 1.31454 | -4.7047e-07 |
| 3He(trit) | 1.77 | 0.354 | 1.70672 | 1.69021 | 1.77 | 1.71408 | -3.7558e-09 |
| SF6 | 6.30723 | 1.26145 | 5.04848 | 5.11726 | 4.95363 | 5.11851 | -1.07306 |
| 14C | 82.94268 | 16.58854 | 79.9321 | 79.783 | 80.12633 | 79.80211 | -0.16978 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 29.80647 |
| Relative L1 at L1 optimum (%) | 24.85674 |
| Relative L1 at chi-square optimum (%) | 28.82448 |
| Published chi-square | 1.04575 |
| Chi-square at L1 optimum | 1.18028 |
| Chi-square at chi-square optimum | 1.04073 |
| L1 optimum distance from published point | 0.00491 |
| Chi-square optimum distance from published point | 0.00033603 |
| Distance between deterministic optima | 0.00487 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00849 |
| Minimum bulk ESS | 1033.65798 |
| Minimum tail ESS | 1462.16718 |
| Mean acceptance rate | 0.06433 |
| Minimum sampled relative L1 (%) | 24.90365 |
| Maximum absolute parameter correlation | 0.9047 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 14.73335 | [13.57176, 15.26072] | 0.05732 |
| std | 5.60638 | [4.8967, 6.4458] | 0.13815 |
| p10 | 8.65736 | [6.88622, 9.55586] | 0.15418 |
| p25 | 10.77564 | [9.00131, 11.5982] | 0.1205 |
| p50 | 13.79514 | [12.24817, 14.42921] | 0.07905 |
| p75 | 17.64428 | [16.58363, 18.11586] | 0.04342 |
| p90 | 22.0975 | [21.29038, 22.51973] | 0.02782 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
