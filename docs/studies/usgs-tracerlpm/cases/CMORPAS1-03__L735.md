:orphan:

# CMORPAS1-03__L735

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 4He |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1.8416e+05] | 61386 | 61382 | 61382 | 61328 | [59621, 63022] | 0.02773 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 1.7294e-05 | 3.4589e-06 | 1.7296e-05 | 1.7296e-05 | 1.7294e-05 | 1.7294e-05 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.00709 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 1.2584e-07 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 2.3648e-05 |
| Chi-square optimum distance from published point | 2.3648e-05 |
| Distance between deterministic optima | 0 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00659 |
| Minimum bulk ESS | 1199.18932 |
| Minimum tail ESS | 1460.00248 |
| Mean acceptance rate | 0.73457 |
| Minimum sampled relative L1 (%) | 0.00040147 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 61328 | [59621, 63022] | 0.02773 |
| std | 8673.03308 | [8431.69721, 8912.69387] | 0.02773 |
| p10 | 50694 | [49283, 52095] | 0.02773 |
| p25 | 55213 | [53677, 56739] | 0.02773 |
| p50 | 60721 | [59032, 62399] | 0.02773 |
| p75 | 66781 | [64923, 68627] | 0.02773 |
| p90 | 72740 | [70716, 74750] | 0.02773 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
