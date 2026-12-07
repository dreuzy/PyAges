:orphan:

# HPAQPAS1-20__L1167

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 495.5734] | 165.19113 | 148.67228 | 121.96342 | 283.83762 | [140.30417, 434.21156] | 0.51774 |
| fraction_component_1 | [0, 1] | 0.48132 | 0.48474 | 0.4859 | 0.49047 | [0.4788, 0.51348] | 0.03536 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.87147 | 0.09357 | 1.88025 | 1.85724 | 1.87147 | 1.88087 | 4.6296e-12 |
| SF6 | 4.65941 | 2.53591 | 1.67615 | 1.70711 | 1.71926 | 1.72338 | -1.1594 |
| 14C | 101.96645 | 10.19664 | 72.93863 | 72.86431 | 72.92044 | 72.99003 | -2.84859 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 92.6636 |
| Relative L1 at L1 optimum (%) | 91.58715 |
| Relative L1 at chi-square optimum (%) | 91.93243 |
| Published chi-square | 9.52432 |
| Chi-square at L1 optimum | 9.45866 |
| Chi-square at chi-square optimum | 9.42613 |
| L1 optimum distance from published point | 0.02369 |
| Chi-square optimum distance from published point | 0.06177 |
| Distance between deterministic optima | 0.03812 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01453 |
| Minimum bulk ESS | 220.85731 |
| Minimum tail ESS | 769.84565 |
| Mean acceptance rate | 0.49887 |
| Minimum sampled relative L1 (%) | 91.59327 |
| Maximum absolute parameter correlation | 0.05119 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 153.46472 | [80.55281, 228.66588] | 0.48256 |
| std | 134.9447 | [61.8178, 211.65985] | 0.5552 |
| p10 | 17.62129 | [17.54033, 17.66455] | 0.00352 |
| p25 | 19.87049 | [19.71057, 19.95802] | 0.00623 |
| p50 | 157.51806 | [26.01311, 304.9734] | 0.88549 |
| p75 | 281.91446 | [139.12577, 430.94375] | 0.51756 |
| p90 | 316.98767 | [156.5104, 484.7335] | 0.51772 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
