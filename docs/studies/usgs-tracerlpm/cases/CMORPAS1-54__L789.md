:orphan:

# CMORPAS1-54__L789

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 94701] | 31567 | 31569 | 31569 | 31581 | [31340, 31837] | 0.00786 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 3.78077 | 0.37808 | 3.78077 | 3.78162 | 3.78077 | 3.78077 | 4.0641e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.02236 |
| Relative L1 at L1 optimum (%) | 4.0641e-12 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 4.9986e-06 |
| Chi-square at L1 optimum | 1.6517e-25 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 2.0403e-05 |
| Chi-square optimum distance from published point | 2.0403e-05 |
| Distance between deterministic optima | 3.7263e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00384 |
| Minimum bulk ESS | 1048.16889 |
| Minimum tail ESS | 1181.29112 |
| Mean acceptance rate | 0.74903 |
| Minimum sampled relative L1 (%) | 0.00057699 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 31581 | [31340, 31837] | 0.00786 |
| std | 4466.24903 | [4432.15928, 4502.36585] | 0.00786 |
| p10 | 26105 | [25906, 26316] | 0.00786 |
| p25 | 28432 | [28215, 28662] | 0.00786 |
| p50 | 31269 | [31030, 31522] | 0.00786 |
| p75 | 34390 | [34127, 34668] | 0.00786 |
| p90 | 37458 | [37172, 37761] | 0.00786 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
