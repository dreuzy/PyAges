:orphan:

# BNRFPAS1-12__L930

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.13806 | 0.07217 | 0.13774 | 0.07335 | [0.07152, 0.0773] | 0.03943 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.42947 | 0.00429 | 0.42877 | 0.42975 | 0.22465 | 0.42875 | -47.69129 |
| SF6 | 0.4627 | 0.14935 | 0.87437 | 0.88513 | 0.4627 | 0.88308 | -1.8585e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 91.36226 |
| Relative L1 at L1 optimum (%) | 47.69129 |
| Relative L1 at chi-square optimum (%) | 91.02076 |
| Published chi-square | 8.00496 |
| Chi-square at L1 optimum | 2274.4595 |
| Chi-square at chi-square optimum | 7.95104 |
| L1 optimum distance from published point | 0.06589 |
| Chi-square optimum distance from published point | 0.00031982 |
| Distance between deterministic optima | 0.06557 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.0034 |
| Minimum bulk ESS | 1358.6745 |
| Minimum tail ESS | 1336.75586 |
| Mean acceptance rate | 0.70067 |
| Minimum sampled relative L1 (%) | 47.69207 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 463.76296 | [461.81267, 464.67006] | 0.00308 |
| std | 145.67517 | [144.38575, 148.39074] | 0.01375 |
| p10 | 379.03635 | [375.48244, 380.54673] | 0.00668 |
| p25 | 437.58022 | [436.79217, 437.94199] | 0.00131 |
| p50 | 488.16593 | [487.76551, 488.35104] | 0.00059973 |
| p75 | 539.79926 | [539.53383, 539.92218] | 0.00035972 |
| p90 | 589.39852 | [589.19253, 589.49396] | 0.00025571 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
