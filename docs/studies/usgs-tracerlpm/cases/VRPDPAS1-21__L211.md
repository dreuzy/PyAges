:orphan:

# VRPDPAS1-21__L211

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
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
| mean_age | [0.01, 139.19581] | 46.3986 | 43.0237 | 46.52978 | 44.5502 | [41.45012, 47.83196] | 0.07163 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 87.01377 | 4.35069 | 87.01377 | 87.07582 | 87.01377 | 87.01377 | -3.2663e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.07131 |
| Relative L1 at L1 optimum (%) | 1.6332e-14 |
| Relative L1 at chi-square optimum (%) | 4.8995e-14 |
| Published chi-square | 0.00020342 |
| Chi-square at L1 optimum | 1.0669e-29 |
| Chi-square at chi-square optimum | 9.6021e-29 |
| L1 optimum distance from published point | 0.02425 |
| Chi-square optimum distance from published point | 0.00094249 |
| Distance between deterministic optima | 0.02519 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 0.99973 |
| Minimum bulk ESS | 3778.19782 |
| Minimum tail ESS | 4175.84836 |
| Mean acceptance rate | 0.3829 |
| Minimum sampled relative L1 (%) | 0.00055146 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 44.5502 | [41.45012, 47.83196] | 0.07163 |
| std | 6.30035 | [5.86193, 6.76446] | 0.07163 |
| p10 | 36.82558 | [34.26304, 39.53832] | 0.07163 |
| p25 | 40.10831 | [37.31734, 43.06287] | 0.07163 |
| p50 | 44.10982 | [41.04039, 47.35914] | 0.07163 |
| p75 | 48.51197 | [45.13622, 52.08558] | 0.07163 |
| p90 | 52.84052 | [49.16356, 56.73299] | 0.07163 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
