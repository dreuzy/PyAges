:orphan:

# BISCPAS1-32__L32

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 8.54502 | 8.54899 | 8.53776 | 8.485 | [7.91424, 8.95199] | 0.06115 |
| model_parameter_1 | [1e-06, 10] | 0.30173 | 0.3067 | 0.30776 | 0.31219 | [0.26148, 0.38918] | 0.20452 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.74608 | 0.17461 | 1.74723 | 1.74416 | 1.74608 | 1.74713 | -1.6616e-05 |
| 3He(trit) | 1.27 | 0.254 | 1.26944 | 1.25728 | 1.27 | 1.26948 | -5.9105e-09 |
| 14C | 95.32789 | 19.06558 | 97.70163 | 97.53474 | 97.54086 | 97.53419 | 0.11607 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.42648 |
| Relative L1 at L1 optimum (%) | 2.32159 |
| Relative L1 at chi-square optimum (%) | 2.41541 |
| Published chi-square | 0.01603 |
| Chi-square at L1 optimum | 0.01347 |
| Chi-square at chi-square optimum | 0.01343 |
| L1 optimum distance from published point | 0.000353 |
| Chi-square optimum distance from published point | 0.00042973 |
| Distance between deterministic optima | 0.00010909 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00846 |
| Minimum bulk ESS | 1166.78761 |
| Minimum tail ESS | 1020.82535 |
| Mean acceptance rate | 0.09797 |
| Minimum sampled relative L1 (%) | 2.41155 |
| Maximum absolute parameter correlation | 0.9318 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.485 | [7.91424, 8.95199] | 0.06115 |
| std | 6.70771 | [6.42541, 7.02398] | 0.04462 |
| p10 | 2.68745 | [2.20437, 3.11802] | 0.16998 |
| p25 | 4.02357 | [3.40017, 4.54793] | 0.14263 |
| p50 | 6.51448 | [5.75105, 7.12497] | 0.10545 |
| p75 | 10.72382 | [9.96476, 11.31502] | 0.06296 |
| p90 | 16.68743 | [16.12497, 17.12197] | 0.02987 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
