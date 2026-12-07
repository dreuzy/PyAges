:orphan:

# PDBRPAS1-52__L627

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.27214 | 9.28581 | 8.31621 | 9.17469 | [8.74196, 9.41676] | 0.03678 |
| model_parameter_1 | [1e-06, 10] | 0.02066 | 0.04922 | 0.01909 | 0.05421 | [0.01592, 0.12921] | 1.04493 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.91536 | 0.39154 | 4.03811 | 4.02647 | 3.91536 | 4.01437 | -1.0359e-08 |
| 3He(trit) | 2.65 | 0.53 | 2.38218 | 2.37249 | 2.64325 | 2.38357 | -0.01274 |
| SF6 | 6.84267 | 0.71774 | 6.02717 | 6.10034 | 5.86793 | 6.08727 | -1.35807 |
| 14C | 126.45142 | 25.29028 | 103.67172 | 103.49151 | 104.15135 | 103.51916 | -0.88176 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 42.31537 |
| Relative L1 at L1 optimum (%) | 32.13518 |
| Relative L1 at chi-square optimum (%) | 41.75752 |
| Published chi-square | 2.24858 |
| Chi-square at L1 optimum | 2.62202 |
| Chi-square at chi-square optimum | 2.24657 |
| L1 optimum distance from published point | 0.00745 |
| Chi-square optimum distance from published point | 0.00033073 |
| Distance between deterministic optima | 0.00718 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.02387 |
| Minimum bulk ESS | 192.79552 |
| Minimum tail ESS | 134.73273 |
| Mean acceptance rate | 0.09167 |
| Minimum sampled relative L1 (%) | 32.03745 |
| Maximum absolute parameter correlation | 0.78255 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 9.17469 | [8.74196, 9.41676] | 0.03678 |
| std | 3.02156 | [1.63907, 4.54317] | 0.48056 |
| p10 | 5.82487 | [4.23921, 7.17154] | 0.25171 |
| p25 | 7.06238 | [5.65405, 7.98686] | 0.16516 |
| p50 | 8.73736 | [7.8622, 9.08894] | 0.0702 |
| p75 | 10.82685 | [9.91885, 11.20396] | 0.05935 |
| p90 | 13.26957 | [11.20219, 14.84516] | 0.13727 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
