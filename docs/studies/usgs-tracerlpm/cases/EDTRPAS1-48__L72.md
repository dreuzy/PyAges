:orphan:

# EDTRPAS1-48__L72

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | EDCBPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 2.91969 | 2.86811 | 2.86898 | 4.69478 | [2.78474, 8.59495] | 0.61879 |
| model_parameter_1 | [1e-06, 10] | 0.23689 | 0.07292 | 0.08101 | 4.25372 | [0.9497, 8.66197] | 0.90653 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.60815 | 0.02608 | 2.61091 | 2.61309 | 2.60815 | 2.60818 | -4.9133e-10 |
| SF6 | 8.60845 | 1.90435 | 8.2962 | 8.37564 | 8.38735 | 8.38723 | -0.1161 |
| 14C | 85.11484 | 8.51148 | 83.85763 | 83.71531 | 83.68422 | 83.68488 | -0.16808 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.53815 |
| Relative L1 at L1 optimum (%) | 4.24921 |
| Relative L1 at chi-square optimum (%) | 4.25112 |
| Published chi-square | 0.07789 |
| Chi-square at L1 optimum | 0.04173 |
| Chi-square at chi-square optimum | 0.04172 |
| L1 optimum distance from published point | 0.0116 |
| Chi-square optimum distance from published point | 0.01103 |
| Distance between deterministic optima | 0.00057233 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01241 |
| Minimum bulk ESS | 309.03025 |
| Minimum tail ESS | 601.50349 |
| Mean acceptance rate | 0.71617 |
| Minimum sampled relative L1 (%) | 4.29273 |
| Maximum absolute parameter correlation | 0.67531 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4.69478 | [2.78474, 8.59495] | 0.61879 |
| std | 13.49735 | [3.99219, 33.20191] | 1.08205 |
| p10 | 0.22958 | [0.12026, 0.48766] | 0.80014 |
| p25 | 0.44753 | [0.23792, 0.84558] | 0.67891 |
| p50 | 1.15226 | [0.62679, 1.76471] | 0.49378 |
| p75 | 3.50516 | [2.14423, 4.54593] | 0.3426 |
| p90 | 10.21246 | [5.93578, 16.30536] | 0.50769 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
