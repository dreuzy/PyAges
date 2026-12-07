:orphan:

# FLORPAS1-48__L88

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 25.37722 | 26.84984 | 25.76319 | 26.66727 | [26.2037, 26.92109] | 0.01345 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.82445 | 0.08245 | 0.92158 | 0.90162 | 0.94962 | 0.90713 | 1.51815 |
| SF6 | 2.09955 | 0.41991 | 2.32074 | 2.3852 | 2.09955 | 2.30809 | 2.6773e-10 |
| 14C | 118.6 | 23.72 | 115.25292 | 114.9124 | 116.41895 | 115.31703 | -0.09195 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 26.07455 |
| Relative L1 at L1 optimum (%) | 17.0205 |
| Relative L1 at chi-square optimum (%) | 22.72849 |
| Published chi-square | 1.36304 |
| Chi-square at L1 optimum | 2.31324 |
| Chi-square at chi-square optimum | 1.27137 |
| L1 optimum distance from published point | 0.01473 |
| Chi-square optimum distance from published point | 0.00386 |
| Distance between deterministic optima | 0.01087 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00313 |
| Minimum bulk ESS | 2758.01199 |
| Minimum tail ESS | 3834.05128 |
| Mean acceptance rate | 0.6953 |
| Minimum sampled relative L1 (%) | 17.02066 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 26.66727 | [26.2037, 26.92109] | 0.01345 |
| std | 1.1926 | [1.17187, 1.20395] | 0.01345 |
| p10 | 25.15728 | [24.71997, 25.39673] | 0.01345 |
| p25 | 25.84927 | [25.39992, 26.0953] | 0.01345 |
| p50 | 26.64063 | [26.17753, 26.8942] | 0.01345 |
| p75 | 27.45623 | [26.97895, 27.71756] | 0.01345 |
| p90 | 28.21147 | [27.72106, 28.47999] | 0.01345 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
