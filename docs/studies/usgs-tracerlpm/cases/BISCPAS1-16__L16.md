:orphan:

# BISCPAS1-16__L16

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 18.6707 | 18.72042 | 16.47785 | 23.00336 | [16.91016, 39.29727] | 0.48661 |
| model_parameter_1 | [1e-06, 10] | 0.06512 | 2.42231 | 2.74473 | 3.78963 | [2.26873, 7.01464] | 0.62617 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.04389 | 0.20439 | 1.20477 | 1.19076 | 1.85866 | 1.92016 | -0.90624 |
| 3He(trit) | 4.77 | 0.954 | 2.65999 | 2.60937 | 4.77 | 4.17395 | -1.0713e-10 |
| SF6 | 7.87254 | 1.57451 | 4.15046 | 4.22203 | 6.09362 | 6.40155 | -1.12982 |
| 14C | 87.81081 | 17.56216 | 98.66503 | 98.44357 | 93.48696 | 92.84527 | 0.3232 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 145.51568 |
| Relative L1 at L1 optimum (%) | 38.12298 |
| Relative L1 at chi-square optimum (%) | 42.96747 |
| Published chi-square | 28.29416 |
| Chi-square at L1 optimum | 2.20224 |
| Chi-square at chi-square optimum | 1.71179 |
| L1 optimum distance from published point | 0.16668 |
| Chi-square optimum distance from published point | 0.19011 |
| Distance between deterministic optima | 0.02777 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.02601 |
| Minimum bulk ESS | 268.50229 |
| Minimum tail ESS | 315.97742 |
| Mean acceptance rate | 0.6815 |
| Minimum sampled relative L1 (%) | 38.1275 |
| Maximum absolute parameter correlation | 0.93941 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23.00336 | [16.91016, 39.29727] | 0.48661 |
| std | 62.73591 | [36.39091, 145.47798] | 0.86941 |
| p10 | 1.10198 | [0.92565, 1.26695] | 0.15485 |
| p25 | 2.14487 | [1.80595, 2.39223] | 0.13667 |
| p50 | 5.45091 | [4.66486, 5.88144] | 0.11159 |
| p75 | 16.6686 | [14.60749, 19.77231] | 0.15493 |
| p90 | 51.99582 | [40.37221, 75.06978] | 0.33366 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
