:orphan:

# PDBRPAS1-02__L588

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 15.79752 | 15.48716 | 15.65667 | 15.6756 | [15.00048, 16.45319] | 0.04634 |
| model_parameter_1 | [1e-06, 10] | 0.12451 | 0.13812 | 0.13283 | 0.13226 | [0.1098, 0.15425] | 0.16805 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.50157 | 0.35016 | 3.49629 | 3.46159 | 3.52002 | 3.4962 | 0.05269 |
| 3He(trit) | 6.94 | 1.388 | 6.95068 | 6.81486 | 6.94 | 6.951 | -1.8896e-08 |
| 14C | 113.81964 | 22.76393 | 109.2796 | 109.03879 | 108.84324 | 108.95984 | -0.21861 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.14522 |
| Relative L1 at L1 optimum (%) | 4.8991 |
| Relative L1 at chi-square optimum (%) | 4.5815 |
| Published chi-square | 0.06527 |
| Chi-square at L1 optimum | 0.05057 |
| Chi-square at chi-square optimum | 0.04587 |
| L1 optimum distance from published point | 0.0024 |
| Chi-square optimum distance from published point | 0.00116 |
| Distance between deterministic optima | 0.00126 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.016 |
| Minimum bulk ESS | 407.8125 |
| Minimum tail ESS | 128.22269 |
| Mean acceptance rate | 0.14253 |
| Minimum sampled relative L1 (%) | 4.42304 |
| Maximum absolute parameter correlation | 0.89179 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 15.6756 | [15.00048, 16.45319] | 0.04634 |
| std | 8.05296 | [7.67466, 8.37176] | 0.04328 |
| p10 | 7.43591 | [6.70395, 8.36999] | 0.11203 |
| p25 | 9.93401 | [9.12197, 10.93512] | 0.09126 |
| p50 | 13.85992 | [13.0307, 14.84198] | 0.06534 |
| p75 | 19.41117 | [18.70824, 20.21459] | 0.0388 |
| p90 | 26.17836 | [25.73013, 26.66001] | 0.01776 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
