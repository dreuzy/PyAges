:orphan:

# PDBRPAS1-45__L620

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 8.54426 | 8.48447 | 8.48549 | 8.47614 | [7.94641, 8.91331] | 0.05704 |
| model_parameter_1 | [1e-06, 10] | 0.39115 | 0.40932 | 0.40919 | 0.41022 | [0.34865, 0.49955] | 0.18393 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.48276 | 0.34828 | 3.48285 | 3.46575 | 3.48277 | 3.4826 | 3.6336e-05 |
| 3He(trit) | 2.94 | 0.588 | 2.93995 | 2.89905 | 2.94 | 2.94008 | -1.3225e-09 |
| 14C | 104.02327 | 20.80465 | 104.11427 | 103.8994 | 103.86415 | 103.86482 | -0.00765 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.00023 |
| Relative L1 at L1 optimum (%) | 0.15333 |
| Relative L1 at chi-square optimum (%) | 0.15962 |
| Published chi-square | 0.00727 |
| Chi-square at L1 optimum | 5.8501e-05 |
| Chi-square at chi-square optimum | 5.8236e-05 |
| L1 optimum distance from published point | 0.00135 |
| Chi-square optimum distance from published point | 0.00134 |
| Distance between deterministic optima | 1.2124e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01218 |
| Minimum bulk ESS | 886.95999 |
| Minimum tail ESS | 844.97947 |
| Mean acceptance rate | 0.19977 |
| Minimum sampled relative L1 (%) | 0.20012 |
| Maximum absolute parameter correlation | 0.9197 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.47614 | [7.94641, 8.91331] | 0.05704 |
| std | 7.68921 | [7.39666, 8.02582] | 0.04091 |
| p10 | 2.28639 | [1.89224, 2.64091] | 0.16372 |
| p25 | 3.55388 | [3.02647, 4.01397] | 0.13893 |
| p50 | 6.07642 | [5.37702, 6.65569] | 0.10522 |
| p75 | 10.64906 | [9.89475, 11.24903] | 0.06359 |
| p90 | 17.54071 | [16.99219, 17.9957] | 0.02861 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
