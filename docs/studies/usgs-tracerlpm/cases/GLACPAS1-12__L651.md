:orphan:

# GLACPAS1-12__L651

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6 |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 13.48848 | 13.5227 | 13.65481 | 13.50683 | [13.32506, 13.64776] | 0.01195 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.02821 | 0.60282 | 7.07693 | 7.05222 | 7.04916 | 7.0378 | 1.69361 |
| 3He(trit) | 13.43247 | 2.68649 | 13.538 | 13.35384 | 13.43247 | 13.73845 | -1.3026e-13 |
| SF6 | 6.00216 | 1.20043 | 5.01042 | 5.06995 | 5.06315 | 5.03698 | -0.78223 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 33.10363 |
| Relative L1 at L1 optimum (%) | 32.58074 |
| Relative L1 at chi-square optimum (%) | 35.10624 |
| Published chi-square | 3.48948 |
| Chi-square at L1 optimum | 3.48021 |
| Chi-square at chi-square optimum | 3.46429 |
| L1 optimum distance from published point | 0.00034221 |
| Chi-square optimum distance from published point | 0.00166 |
| Distance between deterministic optima | 0.00132 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00457 |
| Minimum bulk ESS | 1312.85302 |
| Minimum tail ESS | 1245.48788 |
| Mean acceptance rate | 0.732 |
| Minimum sampled relative L1 (%) | 32.58091 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 13.50683 | [13.32506, 13.64776] | 0.01195 |
| std | 9.84776 | [9.71524, 9.95051] | 0.01195 |
| p10 | 4.69663 | [4.63343, 4.74564] | 0.01195 |
| p25 | 6.49209 | [6.40473, 6.55983] | 0.01195 |
| p50 | 10.48502 | [10.34392, 10.59441] | 0.01195 |
| p75 | 17.31096 | [17.078, 17.49158] | 0.01195 |
| p90 | 26.33438 | [25.97998, 26.60914] | 0.01195 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
