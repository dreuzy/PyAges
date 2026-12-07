:orphan:

# BISCPAS1-14__L14

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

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
| mean_age | [0.01, 100] | 9.42833 | 9.41854 | 9.43723 | 9.41043 | [8.95696, 9.90611] | 0.05043 |
| model_parameter_1 | [1e-06, 10] | 0.62615 | 0.64554 | 0.64153 | 0.64523 | [0.53985, 0.79491] | 0.19765 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.83386 | 0.18339 | 1.83209 | 1.82763 | 1.83385 | 1.83201 | -7.4552e-06 |
| 3He(trit) | 2.38 | 0.476 | 2.38145 | 2.35037 | 2.38 | 2.38152 | -5.4919e-09 |
| 14C | 85.42106 | 17.08421 | 82.67433 | 82.51327 | 82.49908 | 82.51022 | -0.17103 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.98845 |
| Relative L1 at L1 optimum (%) | 3.42075 |
| Relative L1 at chi-square optimum (%) | 3.57184 |
| Published chi-square | 0.034 |
| Chi-square at L1 optimum | 0.02925 |
| Chi-square at chi-square optimum | 0.02914 |
| L1 optimum distance from published point | 0.00137 |
| Chi-square optimum distance from published point | 0.00109 |
| Distance between deterministic optima | 0.00031313 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.06801 |
| Minimum bulk ESS | 116.44779 |
| Minimum tail ESS | 108.49722 |
| Mean acceptance rate | 0.0932 |
| Minimum sampled relative L1 (%) | 3.5618 |
| Maximum absolute parameter correlation | 0.87441 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 9.41043 | [8.95696, 9.90611] | 0.05043 |
| std | 10.70541 | [10.22665, 11.34716] | 0.05233 |
| p10 | 1.87567 | [1.53384, 2.2277] | 0.18496 |
| p25 | 3.10412 | [2.60433, 3.59677] | 0.15986 |
| p50 | 5.81422 | [5.10289, 6.50402] | 0.12049 |
| p75 | 11.45645 | [10.61969, 12.25453] | 0.07135 |
| p90 | 21.04264 | [20.43066, 21.59424] | 0.02765 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
