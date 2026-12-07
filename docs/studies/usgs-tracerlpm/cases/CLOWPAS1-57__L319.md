:orphan:

# CLOWPAS1-57__L319

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 440.46195] | 146.82065 | 145.57916 | 145.18871 | 144.95255 | [140.79222, 148.16424] | 0.02543 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.67712 | 0.03386 | 0.67905 | 0.67091 | 0.67712 | 0.67908 | 1.9072e-11 |
| SF6 | 1.85496 | 0.795 | 0.20818 | 0.21276 | 0.21685 | 0.21816 | -2.06052 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 89.4465 |
| Relative L1 at L1 optimum (%) | 88.30958 |
| Relative L1 at chi-square optimum (%) | 88.53 |
| Published chi-square | 4.30055 |
| Chi-square at L1 optimum | 4.24573 |
| Chi-square at chi-square optimum | 4.24236 |
| L1 optimum distance from published point | 0.00282 |
| Chi-square optimum distance from published point | 0.00371 |
| Distance between deterministic optima | 0.00088649 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00457 |
| Minimum bulk ESS | 1385.22152 |
| Minimum tail ESS | 1486.84122 |
| Mean acceptance rate | 0.7351 |
| Minimum sampled relative L1 (%) | 88.31 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 144.95255 | [140.79222, 148.16424] | 0.02543 |
| std | 79.1065 | [76.83604, 80.85925] | 0.02543 |
| p10 | 38.66446 | [37.55474, 39.52114] | 0.02543 |
| p25 | 75.79539 | [73.61996, 77.47478] | 0.02543 |
| p50 | 141.401 | [137.34261, 144.53401] | 0.02543 |
| p75 | 212.31124 | [206.21763, 217.0154] | 0.02543 |
| p90 | 257.78195 | [250.38328, 263.4936] | 0.02543 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
