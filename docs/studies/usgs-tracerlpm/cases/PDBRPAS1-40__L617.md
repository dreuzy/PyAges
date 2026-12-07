:orphan:

# PDBRPAS1-40__L617

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 32.01698 | 32.21589 | 32.20238 | 74.42905 | [62.54662, 88.14633] | 0.17197 |
| model_parameter_1 | [1e-06, 10] | 0.01242 | 0.01407 | 0.01414 | 1.1298 | [0.4071, 2.88628] | 1.09718 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.02821 | 0.40282 | 4.02822 | 3.90652 | 4.02821 | 4.02821 | -5.7412e-07 |
| 14C | 124.88871 | 24.97774 | 124.88871 | 124.42584 | 124.90474 | 124.88874 | 0.00064159 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.3917 |
| Relative L1 at L1 optimum (%) | 0.01284 |
| Relative L1 at chi-square optimum (%) | 5.6784e-05 |
| Published chi-square | 0.09161 |
| Chi-square at L1 optimum | 4.1163e-07 |
| Chi-square at chi-square optimum | 1.1018e-11 |
| L1 optimum distance from published point | 0.00141 |
| Chi-square optimum distance from published point | 0.00132 |
| Distance between deterministic optima | 9.5659e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 10000 |
| Retained draws represented here | 48006 |
| Maximum R-hat | 1.00922 |
| Minimum bulk ESS | 508.31633 |
| Minimum tail ESS | 102.1295 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 0.89146 |
| Maximum absolute parameter correlation | 0.55278 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 74.42905 | [62.54662, 88.14633] | 0.17197 |
| std | 102.38499 | [68.63299, 206.98569] | 0.67565 |
| p10 | 8.79938 | [4.94403, 19.78826] | 0.84348 |
| p25 | 15.45034 | [9.40762, 29.60019] | 0.65347 |
| p50 | 31.63499 | [22.72377, 51.96031] | 0.46209 |
| p75 | 75.43287 | [63.22057, 96.72284] | 0.22207 |
| p90 | 167.91147 | [144.75099, 205.53515] | 0.181 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
