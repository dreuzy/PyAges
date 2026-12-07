:orphan:

# PDBRPAS1-08__L594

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
| mean_age | [0.01, 130.7244] | 43.5748 | 46.72914 | 45.86112 | 45.96428 | [19.62148, 54.77291] | 0.38238 |
| model_parameter_1 | [1e-06, 10] | 0.13695 | 0.13287 | 0.13188 | 0.12745 | [0.10286, 2.95956] | 11.20722 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.18809 | 0.51881 | 5.18809 | 5.0935 | 5.18508 | 5.18809 | -0.00579 |
| 14C | 122.29533 | 24.45907 | 122.29533 | 122.20471 | 122.13771 | 122.29534 | -0.00644 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.8972 |
| Relative L1 at L1 optimum (%) | 0.18678 |
| Relative L1 at chi-square optimum (%) | 8.3412e-06 |
| Published chi-square | 0.03325 |
| Chi-square at L1 optimum | 7.5046e-05 |
| Chi-square at chi-square optimum | 1.4388e-13 |
| L1 optimum distance from published point | 0.01707 |
| Chi-square optimum distance from published point | 0.01237 |
| Distance between deterministic optima | 0.0047 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.29778 |
| Minimum bulk ESS | 17.35469 |
| Minimum tail ESS | 41.78682 |
| Mean acceptance rate | 0.5242 |
| Minimum sampled relative L1 (%) | 0.09592 |
| Maximum absolute parameter correlation | 0.70777 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 45.96428 | [19.62148, 54.77291] | 0.38238 |
| std | 25.19797 | [16.63919, 30.10235] | 0.26715 |
| p10 | 21.82246 | [0.61784, 26.92027] | 0.60265 |
| p25 | 28.87737 | [1.21491, 35.52546] | 0.59407 |
| p50 | 40.4059 | [2.94043, 48.93708] | 0.56918 |
| p75 | 57.56154 | [9.65116, 67.82805] | 0.50535 |
| p90 | 77.03092 | [36.09073, 90.74147] | 0.35473 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
