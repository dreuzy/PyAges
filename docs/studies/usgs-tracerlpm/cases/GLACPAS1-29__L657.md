:orphan:

# GLACPAS1-29__L657

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6 |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 16.33218 | 15.65126 | 16.41044 | 16.05674 | [15.55297, 16.66915] | 0.03476 |
| model_parameter_1 | [1e-06, 10] | 0.31289 | 0.15215 | 0.30313 | 0.24013 | [0.14539, 0.34024] | 0.40572 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 8.79624 | 0.87962 | 8.95547 | 8.88041 | 9.31891 | 8.90555 | 0.59419 |
| 3He(trit) | 27.83603 | 5.56721 | 27.36757 | 27.00355 | 27.83603 | 27.46195 | 3.8539e-09 |
| SF6 | 4.77434 | 0.95487 | 4.4923 | 4.54746 | 4.77434 | 4.54 | 4.4748e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 8.69976 |
| Relative L1 at L1 optimum (%) | 5.94194 |
| Relative L1 at chi-square optimum (%) | 7.49504 |
| Published chi-square | 0.08797 |
| Chi-square at L1 optimum | 0.35307 |
| Chi-square at chi-square optimum | 0.08019 |
| L1 optimum distance from published point | 0.01234 |
| Chi-square optimum distance from published point | 0.00088468 |
| Distance between deterministic optima | 0.01195 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00412 |
| Minimum bulk ESS | 1530.32346 |
| Minimum tail ESS | 1344.80202 |
| Mean acceptance rate | 0.1696 |
| Minimum sampled relative L1 (%) | 6.04089 |
| Maximum absolute parameter correlation | 0.86297 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.05674 | [15.55297, 16.66915] | 0.03476 |
| std | 12.97561 | [12.37227, 13.65055] | 0.04926 |
| p10 | 4.46394 | [3.42275, 5.52836] | 0.23585 |
| p25 | 6.81441 | [5.89585, 7.79952] | 0.13968 |
| p50 | 12.07818 | [11.41185, 12.84182] | 0.0592 |
| p75 | 21.10872 | [20.70434, 21.54342] | 0.01988 |
| p90 | 33.07178 | [32.45647, 33.55623] | 0.01663 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
