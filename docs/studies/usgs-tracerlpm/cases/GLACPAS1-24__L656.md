:orphan:

# GLACPAS1-24__L656

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit) |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 109.33] | 36.44333 | 37.11589 | 37.11589 | 38.84071 | [36.85962, 40.42336] | 0.04588 |
| model_parameter_1 | [1e-06, 18.91524] | 3.58305 | 4.50838 | 4.50838 | 9.07662 | [3.54349, 14.54375] | 0.60597 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 12.12853 | 1.21285 | 12.12852 | 11.76865 | 12.12853 | 12.12853 | -2.1767e-10 |
| 3He(trit) | 123.30989 | 24.66198 | 123.30989 | 120.38106 | 123.30989 | 123.30989 | -9.0505e-08 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.34234 |
| Relative L1 at L1 optimum (%) | 1.8123e-06 |
| Relative L1 at chi-square optimum (%) | 1.0198e-11 |
| Published chi-square | 0.10214 |
| Chi-square at L1 optimum | 8.1912e-15 |
| Chi-square at chi-square optimum | 2.331e-25 |
| L1 optimum distance from published point | 0.03486 |
| Chi-square optimum distance from published point | 0.03486 |
| Distance between deterministic optima | 1.7975e-08 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02596 |
| Minimum bulk ESS | 226.37187 |
| Minimum tail ESS | 323.68518 |
| Mean acceptance rate | 0.23403 |
| Minimum sampled relative L1 (%) | 0.1459 |
| Maximum absolute parameter correlation | 0.91759 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 38.84071 | [36.85962, 40.42336] | 0.04588 |
| std | 3.86369 | [2.59619, 8.08778] | 0.71067 |
| p10 | 35.35455 | [29.50316, 38.08433] | 0.12136 |
| p25 | 36.06067 | [30.98852, 38.56237] | 0.10502 |
| p50 | 37.60423 | [34.29764, 39.62518] | 0.07084 |
| p75 | 40.67828 | [39.72057, 41.45278] | 0.02129 |
| p90 | 44.11225 | [43.73888, 47.32319] | 0.04063 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
