:orphan:

# METXPAS1-33__L353

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 21827] | 7275.71472 | 7276.85714 | 7276.85714 | 7667.35914 | [7394.4133, 7932.2007] | 0.03507 |
| fraction_component_1 | [0, 1] | 0.03733 | 0.03848 | 0.03848 | 0.03849 | [0.03737, 0.03953] | 0.02804 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.11285 | 0.01129 | 0.11285 | 0.10947 | 0.11285 | 0.11285 | 6.2716e-14 |
| 14C | 45.42948 | 4.54295 | 45.42948 | 45.42871 | 45.42948 | 45.42948 | 1.3451e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.99666 |
| Relative L1 at L1 optimum (%) | 1.9722e-12 |
| Relative L1 at chi-square optimum (%) | 1.3742e-13 |
| Published chi-square | 0.0897 |
| Chi-square at L1 optimum | 2.2026e-26 |
| Chi-square at chi-square optimum | 1.5807e-28 |
| L1 optimum distance from published point | 0.00081581 |
| Chi-square optimum distance from published point | 0.00081581 |
| Distance between deterministic optima | 7.2206e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00467 |
| Minimum bulk ESS | 1693.41312 |
| Minimum tail ESS | 2056.56065 |
| Mean acceptance rate | 0.00873 |
| Minimum sampled relative L1 (%) | 0.17003 |
| Maximum absolute parameter correlation | 0.0831 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 7373.50218 | [7111.05655, 7627.96998] | 0.03505 |
| std | 1816.69216 | [1748.80634, 1883.78656] | 0.03715 |
| p10 | 6128.47672 | [5910.12543, 6339.75261] | 0.03505 |
| p25 | 6809.01389 | [6566.16313, 7043.58954] | 0.03506 |
| p50 | 7538.53665 | [7269.46797, 7797.53263] | 0.03502 |
| p75 | 8313.4364 | [8016.48689, 8598.91526] | 0.03503 |
| p90 | 9066.00815 | [8742.5434, 9377.82296] | 0.03504 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
