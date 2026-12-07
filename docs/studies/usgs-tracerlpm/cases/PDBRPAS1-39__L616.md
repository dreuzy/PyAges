:orphan:

# PDBRPAS1-39__L616

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 30.49846 | 31.41182 | 100 | 98.45373 | [95.3663, 99.70158] | 0.02202 |
| model_parameter_1 | [1e-06, 10] | 0.01359 | 0.02194 | 1.2984 | 1.10854 | [1.05148, 1.18604] | 0.0607 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.21317 | 0.22132 | 2.51502 | 2.44618 | 2.8029 | 2.42635 | 2.66466 |
| 3He(trit) | 19.09 | 3.818 | 13.41998 | 13.00077 | 19.09 | 24.01342 | -3.8894e-09 |
| SF6 | 1.43491 | 0.31425 | 1.44882 | 1.49181 | 1.44103 | 1.62563 | 0.01948 |
| 14C | 109.48667 | 21.89733 | 122.64245 | 122.22775 | 124.16325 | 110.36775 | 0.67024 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 58.02816 |
| Relative L1 at L1 optimum (%) | 40.478 |
| Relative L1 at chi-square optimum (%) | 49.519 |
| Published chi-square | 4.02347 |
| Chi-square at L1 optimum | 7.55002 |
| Chi-square at chi-square optimum | 2.96067 |
| L1 optimum distance from published point | 0.00649 |
| Chi-square optimum distance from published point | 0.49983 |
| Distance between deterministic optima | 0.49337 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01305 |
| Minimum bulk ESS | 637.50781 |
| Minimum tail ESS | 716.59866 |
| Mean acceptance rate | 0.56363 |
| Minimum sampled relative L1 (%) | 42.94387 |
| Maximum absolute parameter correlation | 0.71696 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 98.45373 | [95.3663, 99.70158] | 0.02202 |
| std | 146.98394 | [139.24775, 152.39986] | 0.04474 |
| p10 | 13.03528 | [12.33889, 13.38226] | 0.04002 |
| p25 | 22.9624 | [21.88342, 23.45066] | 0.03413 |
| p50 | 47.92607 | [46.28942, 48.8227] | 0.02643 |
| p75 | 109.60495 | [106.8044, 111.29608] | 0.02049 |
| p90 | 234.53998 | [226.30724, 237.98832] | 0.0249 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
