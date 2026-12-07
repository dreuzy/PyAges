:orphan:

# HPAQPAS1-67__L1174

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | HPAQPAS1 |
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
| c2__mean_age | [0.01, 40250] | 13417 | 13385 | 13385 | 13449 | [12531, 14511] | 0.07359 |
| fraction_component_1 | [0, 1] | 0.25159 | 0.24883 | 0.24883 | 0.24912 | [0.24224, 0.2567] | 0.02903 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.2163 | 0.11082 | 2.2163 | 2.24085 | 2.2163 | 2.2163 | -7.2135e-13 |
| 14C | 33.72759 | 3.37276 | 33.72759 | 33.87414 | 33.72759 | 33.72759 | -1.4747e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.54232 |
| Relative L1 at L1 optimum (%) | 3.7542e-12 |
| Relative L1 at chi-square optimum (%) | 1.6854e-13 |
| Published chi-square | 0.05098 |
| Chi-square at L1 optimum | 5.2056e-25 |
| Chi-square at chi-square optimum | 2.8405e-28 |
| L1 optimum distance from published point | 0.00203 |
| Chi-square optimum distance from published point | 0.00203 |
| Distance between deterministic optima | 1.2249e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00964 |
| Minimum bulk ESS | 1751.88566 |
| Minimum tail ESS | 2169.76731 |
| Mean acceptance rate | 0.01807 |
| Minimum sampled relative L1 (%) | 0.06341 |
| Maximum absolute parameter correlation | 0.4414 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10101 | [9462.76152, 10849] | 0.06861 |
| std | 6019.88365 | [5583.91812, 6524.86148] | 0.07815 |
| p10 | 57.3511 | [57.10259, 57.58928] | 0.00424 |
| p25 | 8404.99294 | [78.06592, 9525.50711] | 0.56201 |
| p50 | 12535 | [11699, 13489] | 0.0714 |
| p75 | 14154 | [13199, 15250] | 0.07243 |
| p90 | 15576 | [14517, 16795] | 0.07311 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
