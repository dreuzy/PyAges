:orphan:

# PDBRPAS1-21__L605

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
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 32.9503 | 32.95036 | 32.92798 | 75.94071 | [34.00474, 88.49351] | 0.35876 |
| model_parameter_1 | [1e-06, 10] | 0.00533 | 0.00956 | 0.00967 | 1.02967 | [0.03383, 2.53085] | 1.21254 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.38871 | 0.33887 | 3.38884 | 3.28767 | 3.38871 | 3.38871 | -4.0928e-07 |
| 14C | 125.58555 | 25.11711 | 125.54113 | 125.02651 | 125.61003 | 125.58562 | 0.0009747 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.42709 |
| Relative L1 at L1 optimum (%) | 0.0195 |
| Relative L1 at chi-square optimum (%) | 5.8737e-05 |
| Published chi-square | 0.08941 |
| Chi-square at L1 optimum | 9.5003e-07 |
| Chi-square at chi-square optimum | 7.5807e-12 |
| L1 optimum distance from published point | 0.0002989 |
| Chi-square optimum distance from published point | 0.00034476 |
| Distance between deterministic optima | 0.00015847 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.15287 |
| Minimum bulk ESS | 29.05564 |
| Minimum tail ESS | 23.56561 |
| Mean acceptance rate | 0.56367 |
| Minimum sampled relative L1 (%) | 1.30329 |
| Maximum absolute parameter correlation | 0.65485 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 75.94071 | [34.00474, 88.49351] | 0.35876 |
| std | 102.8574 | [7.66049, 194.44347] | 0.90797 |
| p10 | 10.20493 | [5.59312, 26.75397] | 1.03679 |
| p25 | 17.53087 | [10.53682, 32.2605] | 0.61958 |
| p50 | 33.06168 | [24.80096, 51.31473] | 0.40097 |
| p75 | 77.81619 | [36.38849, 97.64557] | 0.3936 |
| p90 | 172.84952 | [38.68879, 209.66558] | 0.49458 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
