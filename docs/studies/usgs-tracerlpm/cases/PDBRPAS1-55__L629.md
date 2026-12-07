:orphan:

# PDBRPAS1-55__L629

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
| mean_age | [0.01, 100] | 31.69065 | 31.6907 | 52.06222 | 53.17495 | [46.94706, 60.37589] | 0.12627 |
| model_parameter_1 | [1e-06, 10] | 0.02189 | 0.02768 | 0.86964 | 0.90098 | [0.78047, 1.02603] | 0.13627 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.5768 | 0.45768 | 4.81501 | 4.67832 | 4.91604 | 4.58732 | 0.7412 |
| 3He(trit) | 36.34 | 7.268 | 33.03187 | 31.96573 | 36.34 | 36.60274 | -2.1247e-07 |
| 14C | 124.34588 | 24.86918 | 125.00792 | 124.59658 | 124.7228 | 111.98399 | 0.01516 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 14.45688 |
| Relative L1 at L1 optimum (%) | 7.71513 |
| Relative L1 at chi-square optimum (%) | 10.89429 |
| Published chi-square | 0.41153 |
| Chi-square at L1 optimum | 0.54961 |
| Chi-square at chi-square optimum | 0.24892 |
| L1 optimum distance from published point | 0.00040927 |
| Chi-square optimum distance from published point | 0.15604 |
| Distance between deterministic optima | 0.15588 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00802 |
| Minimum bulk ESS | 1428.71137 |
| Minimum tail ESS | 843.13716 |
| Mean acceptance rate | 0.6082 |
| Minimum sampled relative L1 (%) | 9.74615 |
| Maximum absolute parameter correlation | 0.83661 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 53.17495 | [46.94706, 60.37589] | 0.12627 |
| std | 71.3672 | [59.18295, 85.73966] | 0.18606 |
| p10 | 8.32422 | [7.82414, 8.97209] | 0.06895 |
| p25 | 14.31565 | [13.39654, 15.47494] | 0.07259 |
| p50 | 28.70939 | [26.51682, 31.27286] | 0.08283 |
| p75 | 61.91088 | [55.60435, 69.04978] | 0.10859 |
| p90 | 123.95092 | [108.10061, 142.31498] | 0.13802 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
