:orphan:

# HPAQPAS1-50__L1169

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 393.72294] | 131.24098 | 83.4366 | 116.86636 | 83.46528 | [83.02501, 84.50064] | 0.00884 |
| fraction_component_1 | [0, 1] | 0.45586 | 0.41692 | 0.45959 | 0.43119 | [0.41496, 0.46177] | 0.05428 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.22571 | 0.06129 | 1.22788 | 1.21666 | 1.22571 | 1.22997 | 6.2673e-11 |
| 3He(trit) | 7.95 | 3.39 | 6.27398 | 6.10421 | 7.95 | 6.2272 | -9.8484e-10 |
| SF6 | 2.96631 | 2.65152 | 1.40481 | 1.43024 | 1.30897 | 1.44195 | -0.62505 |
| 14C | 92.41059 | 9.24106 | 73.20987 | 73.14431 | 72.63582 | 73.20426 | -2.13988 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 96.58794 |
| Relative L1 at L1 optimum (%) | 77.27085 |
| Relative L1 at chi-square optimum (%) | 94.19148 |
| Published chi-square | 5.00048 |
| Chi-square at L1 optimum | 4.96978 |
| Chi-square at chi-square optimum | 4.91325 |
| L1 optimum distance from published point | 0.09016 |
| Chi-square optimum distance from published point | 0.02595 |
| Distance between deterministic optima | 0.06719 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.03894 |
| Minimum bulk ESS | 203.68324 |
| Minimum tail ESS | 228.08848 |
| Mean acceptance rate | 0.03487 |
| Minimum sampled relative L1 (%) | 77.49285 |
| Maximum absolute parameter correlation | 0.19965 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 57.20238 | [55.25555, 58.1296] | 0.02512 |
| std | 31.77438 | [31.51689, 32.35053] | 0.01312 |
| p10 | 19.64516 | [19.50372, 19.72673] | 0.00568 |
| p25 | 22.41012 | [22.10431, 22.59545] | 0.01096 |
| p50 | 70.32857 | [67.56981, 71.45255] | 0.0276 |
| p75 | 84.565 | [83.62983, 85.45515] | 0.01079 |
| p90 | 94.32657 | [93.5362, 95.34896] | 0.00961 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
