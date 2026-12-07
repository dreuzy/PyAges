:orphan:

# BNRFPAS1-03__L905

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 26.59784 | 26.56028 | 26.61393 | 26.65576 | [26.04308, 27.34048] | 0.02434 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 89.50791 | 4.4754 | 89.02081 | 88.78642 | 88.75417 | 88.80027 | -0.16842 |
| 4He | 6.0398e-09 | 3.0199e-10 | 6.0578e-09 | 6.0483e-09 | 6.0398e-09 | 6.052e-09 | 5.4782e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.94745 |
| Relative L1 at L1 optimum (%) | 0.8421 |
| Relative L1 at chi-square optimum (%) | 0.99258 |
| Published chi-square | 0.02679 |
| Chi-square at L1 optimum | 0.02837 |
| Chi-square at chi-square optimum | 0.02663 |
| L1 optimum distance from published point | 0.00037558 |
| Chi-square optimum distance from published point | 0.00016096 |
| Distance between deterministic optima | 0.00053655 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00272 |
| Minimum bulk ESS | 1196.33225 |
| Minimum tail ESS | 1396.91473 |
| Mean acceptance rate | 0.76547 |
| Minimum sampled relative L1 (%) | 0.84221 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 26.65576 | [26.04308, 27.34048] | 0.02434 |
| std | 3.76969 | [3.68305, 3.86653] | 0.02434 |
| p10 | 22.03389 | [21.52744, 22.59988] | 0.02434 |
| p25 | 23.99805 | [23.44645, 24.6145] | 0.02434 |
| p50 | 26.39227 | [25.78564, 27.07022] | 0.02434 |
| p75 | 29.02622 | [28.35905, 29.77183] | 0.02434 |
| p90 | 31.61613 | [30.88942, 32.42826] | 0.02434 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
