:orphan:

# GLACPAS1-06__L648

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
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
| model_parameter_1 | [1e-06, 10] | 0.00675 | 10 | 10 | 6.78586 | [2.87817, 9.27309] | 0.47119 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.84953 | 0.68495 | 6.65767 | 6.65934 | 6.80143 | 6.80143 | -0.07023 |
| SF6 | 8.54812 | 1.70962 | 8.0073 | 8.11639 | 8.15868 | 8.15868 | -0.2278 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.8273 |
| Relative L1 at L1 optimum (%) | 5.25822 |
| Relative L1 at chi-square optimum (%) | 5.25822 |
| Published chi-square | 0.14087 |
| Chi-square at L1 optimum | 0.05682 |
| Chi-square at chi-square optimum | 0.05682 |
| L1 optimum distance from published point | 0.99933 |
| Chi-square optimum distance from published point | 0.99933 |
| Distance between deterministic optima | 1.6035e-12 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00769 |
| Minimum bulk ESS | 1077.15844 |
| Minimum tail ESS | 2002.1544 |
| Mean acceptance rate | 0.82213 |
| Minimum sampled relative L1 (%) | 5.25857 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1 | [1, 1] | 1.1102e-16 |
| std | 3.68398 | [2.39924, 4.30653] | 0.25886 |
| p10 | 0.02611 | [0.01932, 0.05832] | 0.7469 |
| p25 | 0.05169 | [0.03856, 0.11121] | 0.7027 |
| p50 | 0.13833 | [0.10533, 0.27271] | 0.605 |
| p75 | 0.49638 | [0.39716, 0.81275] | 0.41862 |
| p90 | 1.90665 | [1.67717, 2.31489] | 0.16723 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
