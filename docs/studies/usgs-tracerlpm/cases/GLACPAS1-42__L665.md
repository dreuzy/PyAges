:orphan:

# GLACPAS1-42__L665

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 4.68552 | 5.15675 | 5.15675 | 6.64248 | [4.76109, 15.2286] | 0.78792 |
| model_parameter_1 | [1e-06, 10] | 0.4865 | 0.68808 | 0.68808 | 1.74288 | [0.40064, 8.2719] | 2.25812 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 7.38871 | 0.73887 | 7.43369 | 7.38054 | 7.38871 | 7.38871 | -4.2433e-13 |
| SF6 | 6.80817 | 1.36163 | 6.81287 | 6.89905 | 6.80817 | 6.80817 | -7.8209e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.44555 |
| Relative L1 at L1 optimum (%) | 1.9885e-11 |
| Relative L1 at chi-square optimum (%) | 4.1576e-09 |
| Published chi-square | 0.00458 |
| Chi-square at L1 optimum | 7.9173e-25 |
| Chi-square at chi-square optimum | 1.0929e-19 |
| L1 optimum distance from published point | 0.01464 |
| Chi-square optimum distance from published point | 0.01464 |
| Distance between deterministic optima | 3.258e-11 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01542 |
| Minimum bulk ESS | 342.04792 |
| Minimum tail ESS | 292.51594 |
| Mean acceptance rate | 0.37213 |
| Minimum sampled relative L1 (%) | 0.21353 |
| Maximum absolute parameter correlation | 0.8129 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 6.64248 | [4.76109, 15.2286] | 0.78792 |
| std | 12.16839 | [4.22958, 60.01496] | 2.29223 |
| p10 | 0.63014 | [0.29255, 1.30629] | 0.80437 |
| p25 | 1.17873 | [0.57977, 2.03986] | 0.61935 |
| p50 | 2.63076 | [1.54313, 3.75024] | 0.41948 |
| p75 | 6.1716 | [5.05996, 8.3031] | 0.26275 |
| p90 | 15.656 | [9.79107, 28.1446] | 0.58615 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
