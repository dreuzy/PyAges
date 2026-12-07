:orphan:

# GLACPAS1-37__L715

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 507.66778] | 169.22259 | 164.97995 | 164.97995 | 165.06128 | [160.26056, 169.83645] | 0.02901 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.27 | 0.527 | 5.27014 | 5.14027 | 5.27 | 5.27 | -1.5219e-12 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.46164 |
| Relative L1 at L1 optimum (%) | 1.5219e-11 |
| Relative L1 at chi-square optimum (%) | 3.101e-12 |
| Published chi-square | 0.0606 |
| Chi-square at L1 optimum | 2.3161e-24 |
| Chi-square at chi-square optimum | 9.6165e-26 |
| L1 optimum distance from published point | 0.00836 |
| Chi-square optimum distance from published point | 0.00836 |
| Distance between deterministic optima | 3.4056e-13 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00272 |
| Minimum bulk ESS | 879.78359 |
| Minimum tail ESS | 1058.93523 |
| Mean acceptance rate | 0.7395 |
| Minimum sampled relative L1 (%) | 0.00030787 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 165.06128 | [160.26056, 169.83645] | 0.02901 |
| std | 180.81557 | [175.55665, 186.04651] | 0.02901 |
| p10 | 34.66845 | [33.66014, 35.6714] | 0.02901 |
| p25 | 56.76243 | [55.11153, 58.40455] | 0.02901 |
| p50 | 104.91818 | [101.86669, 107.95343] | 0.02901 |
| p75 | 202.44407 | [196.5561, 208.30071] | 0.02901 |
| p90 | 364.38405 | [353.78613, 374.92555] | 0.02901 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
