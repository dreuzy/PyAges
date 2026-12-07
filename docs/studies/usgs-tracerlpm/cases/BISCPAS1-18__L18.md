:orphan:

# BISCPAS1-18__L18

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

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
| mean_age | [0.01, 100] | 22.0517 | 22.05175 | 21.71126 | 21.89277 | [21.02413, 72.85168] | 1.18367 |
| model_parameter_1 | [1e-06, 10] | 0.0926 | 0.09586 | 0.10318 | 0.10636 | [0.08687, 7.82495] | 36.37552 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.29467 | 0.12947 | 1.29405 | 1.27197 | 1.28091 | 1.29373 | -0.10625 |
| 3He(trit) | 5.595 | 1.119 | 5.59826 | 5.45949 | 5.595 | 5.59992 | -1.2962e-07 |
| 14C | 79.53066 | 15.90613 | 78.95565 | 78.76539 | 78.77408 | 78.58291 | -0.04757 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.13728 |
| Relative L1 at L1 optimum (%) | 2.01385 |
| Relative L1 at chi-square optimum (%) | 1.35198 |
| Published chi-square | 0.04771 |
| Chi-square at L1 optimum | 0.01355 |
| Chi-square at chi-square optimum | 0.00362 |
| L1 optimum distance from published point | 0.0002308 |
| Chi-square optimum distance from published point | 0.00252 |
| Distance between deterministic optima | 0.00246 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.44042 |
| Minimum bulk ESS | 12.81672 |
| Minimum tail ESS | 30.49326 |
| Mean acceptance rate | 0.6074 |
| Minimum sampled relative L1 (%) | 1.31494 |
| Maximum absolute parameter correlation | 0.99105 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21.89277 | [21.02413, 72.85168] | 1.18367 |
| std | 9.96567 | [9.31625, 290.65733] | 14.11551 |
| p10 | 11.09349 | [1.74945, 12.39577] | 0.47985 |
| p25 | 14.42096 | [3.48838, 15.74783] | 0.42506 |
| p50 | 19.54065 | [9.48325, 20.60505] | 0.28458 |
| p75 | 26.74324 | [25.8876, 32.14645] | 0.11702 |
| p90 | 34.81257 | [34.25004, 130.98831] | 1.38942 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
