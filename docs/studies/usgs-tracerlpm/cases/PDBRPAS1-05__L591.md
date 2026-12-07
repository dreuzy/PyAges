:orphan:

# PDBRPAS1-05__L591

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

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
| mean_age | [0.01, 100] | 20.95374 | 21.45896 | 21.49979 | 22.13168 | [21.3925, 94.46242] | 1.6508 |
| model_parameter_1 | [1e-06, 10] | 0.00757 | 0.00578 | 0.00582 | 0.03235 | [0.00787, 3.32202] | 51.21608 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.82445 | 0.28245 | 2.91323 | 2.88566 | 2.84264 | 2.83912 | 0.0644 |
| SF6 | 3.08008 | 0.30394 | 3.12169 | 3.19398 | 3.08008 | 3.07121 | -7.5905e-09 |
| 14C | 115.82187 | 23.16437 | 112.25082 | 112.00093 | 112.35069 | 112.38305 | -0.14985 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 9.16389 |
| Relative L1 at L1 optimum (%) | 3.64096 |
| Relative L1 at chi-square optimum (%) | 3.77652 |
| Published chi-square | 0.2146 |
| Chi-square at L1 optimum | 0.0266 |
| Chi-square at chi-square optimum | 0.02559 |
| L1 optimum distance from published point | 0.00358 |
| Chi-square optimum distance from published point | 0.00386 |
| Distance between deterministic optima | 0.00028876 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.61015 |
| Minimum bulk ESS | 10.02943 |
| Minimum tail ESS | 111.19249 |
| Mean acceptance rate | 0.6248 |
| Minimum sampled relative L1 (%) | 3.66057 |
| Maximum absolute parameter correlation | 0.99527 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 22.13168 | [21.3925, 94.46242] | 1.6508 |
| std | 5.58663 | [2.69462, 243.50662] | 21.55253 |
| p10 | 15.31244 | [4.74386, 18.20896] | 0.43968 |
| p25 | 17.81478 | [9.10917, 19.7145] | 0.29766 |
| p50 | 21.6335 | [20.92907, 23.52001] | 0.05988 |
| p75 | 25.23302 | [23.19261, 71.5152] | 0.95753 |
| p90 | 29.24956 | [25.03254, 217.8452] | 3.29599 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
