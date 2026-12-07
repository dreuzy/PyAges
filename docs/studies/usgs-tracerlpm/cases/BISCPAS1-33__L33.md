:orphan:

# BISCPAS1-33__L33

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 5.94452 | 7.45423 | 7.42323 | 52.10458 | [33.30881, 66.5997] | 0.31946 |
| model_parameter_1 | [1e-06, 10] | 0.04916 | 0.04465 | 0.06454 | 7.42458 | [3.97034, 9.43954] | 0.36832 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.74608 | 0.17461 | 1.88359 | 1.87433 | 1.74608 | 1.74664 | 9.5382e-10 |
| 14C | 100.78856 | 20.15771 | 101.03266 | 100.86158 | 101.80481 | 101.78976 | 0.05041 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.41725 |
| Relative L1 at L1 optimum (%) | 1.0083 |
| Relative L1 at chi-square optimum (%) | 1.02522 |
| Published chi-square | 0.53947 |
| Chi-square at L1 optimum | 0.00254 |
| Chi-square at chi-square optimum | 0.00248 |
| L1 optimum distance from published point | 0.01068 |
| Chi-square optimum distance from published point | 0.01051 |
| Distance between deterministic optima | 0.00142 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00305 |
| Minimum bulk ESS | 1722.2821 |
| Minimum tail ESS | 1713.96562 |
| Mean acceptance rate | 0.7579 |
| Minimum sampled relative L1 (%) | 1.68884 |
| Maximum absolute parameter correlation | 0.84877 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 52.10458 | [33.30881, 66.5997] | 0.31946 |
| std | 202.44465 | [95.74758, 283.37237] | 0.4634 |
| p10 | 1.30462 | [1.09745, 1.64412] | 0.20951 |
| p25 | 2.58615 | [2.17996, 3.19838] | 0.1969 |
| p50 | 6.90326 | [5.87748, 8.17485] | 0.1664 |
| p75 | 24.55845 | [20.75253, 28.44145] | 0.15654 |
| p90 | 95.81373 | [72.10446, 114.43733] | 0.22091 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
