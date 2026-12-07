:orphan:

# PDBRPAS1-32__L612

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 7.32611 | 6.38763 | 6.30503 | 7.79446 | [5.9648, 33.05296] | 1.73765 |
| model_parameter_1 | [1e-06, 10] | 0.52301 | 1e-06 | 1e-06 | 0.40594 | [0.0989, 6.83746] | 8.29995 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.40125 | 0.34013 | 3.65488 | 3.64609 | 3.40125 | 3.42197 | 3.5003e-09 |
| SF6 | 7.59042 | 1.93299 | 6.43529 | 6.50472 | 6.61871 | 6.64044 | -0.5027 |
| 14C | 123.0482 | 24.60964 | 103.2988 | 103.12675 | 102.3047 | 102.25277 | -0.8429 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 37.69194 |
| Relative L1 at L1 optimum (%) | 29.65984 |
| Relative L1 at chi-square optimum (%) | 30.02472 |
| Published chi-square | 1.48893 |
| Chi-square at L1 optimum | 0.96319 |
| Chi-square at chi-square optimum | 0.95928 |
| L1 optimum distance from published point | 0.03757 |
| Chi-square optimum distance from published point | 0.03768 |
| Distance between deterministic optima | 0.00058417 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.02793 |
| Minimum bulk ESS | 112.46101 |
| Minimum tail ESS | 350.49836 |
| Mean acceptance rate | 0.34213 |
| Minimum sampled relative L1 (%) | 30.05055 |
| Maximum absolute parameter correlation | 0.90226 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7.79446 | [5.9648, 33.05296] | 1.73765 |
| std | 6.63495 | [2.90235, 119.20119] | 8.76411 |
| p10 | 2.01747 | [0.80088, 3.72314] | 0.72424 |
| p25 | 3.12231 | [1.5357, 4.8313] | 0.52775 |
| p50 | 5.71613 | [3.44844, 6.75985] | 0.28966 |
| p75 | 9.58356 | [6.89302, 17.62982] | 0.56017 |
| p90 | 15.3085 | [9.79675, 64.24093] | 1.77823 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
