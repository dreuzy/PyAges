:orphan:

# OZRKPAS1-47__L158

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 25.57875 | 25.96658 | 26.09596 | 26.07785 | [25.40785, 26.65274] | 0.02387 |
| c2__mean_age | [0.01, 14334] | 4777.85188 | 4777.85141 | 4800.05579 | 4799.19641 | [4447.29114, 5175.53259] | 0.07587 |
| fraction_component_1 | [0, 1] | 0.09766 | 0.09836 | 0.09935 | 0.09926 | [0.09566, 0.10223] | 0.03309 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.25392 | 0.02539 | 0.25392 | 0.25083 | 0.25166 | 0.25392 | -0.08912 |
| SF6 | 0.25404 | 0.05081 | 0.25404 | 0.25982 | 0.25404 | 0.25404 | 1.1198e-09 |
| 14C | 64.43135 | 12.88627 | 64.43135 | 64.40282 | 64.47571 | 64.43135 | 0.00344 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.5349 |
| Relative L1 at L1 optimum (%) | 0.96 |
| Relative L1 at chi-square optimum (%) | 3.7983e-11 |
| Published chi-square | 0.02771 |
| Chi-square at L1 optimum | 0.00795 |
| Chi-square at chi-square optimum | 3.1195e-24 |
| L1 optimum distance from published point | 0.00228 |
| Chi-square optimum distance from published point | 0.00327 |
| Distance between deterministic optima | 0.0013 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 8000 |
| Retained draws represented here | 38406 |
| Maximum R-hat | 1.00223 |
| Minimum bulk ESS | 5287.41744 |
| Minimum tail ESS | 5572.33886 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.43531 |
| Maximum absolute parameter correlation | 0.77525 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4325.424 | [4009.83086, 4663.82519] | 0.0756 |
| std | 1566.02612 | [1445.49081, 1691.78528] | 0.07864 |
| p10 | 2977.69551 | [34.82671, 3363.29422] | 0.5589 |
| p25 | 4147.3953 | [3843.54635, 4473.02241] | 0.07589 |
| p50 | 4659.62469 | [4318.12622, 5024.77838] | 0.07583 |
| p75 | 5164.10059 | [4785.55633, 5568.93353] | 0.07585 |
| p90 | 5644.03487 | [5230.27179, 6086.76345] | 0.07588 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
