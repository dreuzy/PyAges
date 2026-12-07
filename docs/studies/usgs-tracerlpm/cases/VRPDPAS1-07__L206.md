:orphan:

# VRPDPAS1-07__L206

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.70299 | 10.6977 | 10.69759 | 10.8324 | [10.35523, 63.83659] | 2.46858 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.87147 | 0.05871 | 5.87156 | 5.86979 | 5.87147 | 5.87151 | 4.2082e-09 |
| 14C | 55.933 | 2.79665 | 56.12451 | 56.01215 | 56.01032 | 56.01028 | 0.02765 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.17021 |
| Relative L1 at L1 optimum (%) | 0.13824 |
| Relative L1 at chi-square optimum (%) | 0.1388 |
| Published chi-square | 0.00162 |
| Chi-square at L1 optimum | 0.00076446 |
| Chi-square at chi-square optimum | 0.00076406 |
| L1 optimum distance from published point | 5.2919e-05 |
| Chi-square optimum distance from published point | 5.4081e-05 |
| Distance between deterministic optima | 1.1623e-06 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01519 |
| Minimum bulk ESS | 570.3616 |
| Minimum tail ESS | 553.29254 |
| Mean acceptance rate | 0.32853 |
| Minimum sampled relative L1 (%) | 0.13859 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.8324 | [10.35523, 63.83659] | 2.46858 |
| std | 1.53193 | [1.46445, 9.02786] | 2.46858 |
| p10 | 8.95416 | [8.55972, 52.76789] | 2.46858 |
| p25 | 9.75235 | [9.32276, 57.47176] | 2.46858 |
| p50 | 10.72532 | [10.25287, 63.20556] | 2.46858 |
| p75 | 11.79571 | [11.2761, 69.51348] | 2.46858 |
| p90 | 12.84819 | [12.28223, 75.71591] | 2.46858 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
