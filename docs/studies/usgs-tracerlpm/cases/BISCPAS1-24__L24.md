:orphan:

# BISCPAS1-24__L24

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 18.77145 | 18.77147 | 18.57867 | 18.57655 | [17.92198, 19.53048] | 0.04329 |
| model_parameter_1 | [1e-06, 10] | 0.05806 | 0.06033 | 0.06355 | 0.06303 | [0.0481, 0.07522] | 0.21513 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.19749 | 0.11975 | 1.19773 | 1.18507 | 1.18929 | 1.19758 | -0.06852 |
| 3He(trit) | 2.58 | 0.516 | 2.57939 | 2.53769 | 2.58 | 2.57977 | -5.6121e-08 |
| 14C | 76.46407 | 15.29281 | 76.83258 | 76.68082 | 76.69779 | 76.61259 | 0.01528 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.96114 |
| Relative L1 at L1 optimum (%) | 0.99082 |
| Relative L1 at chi-square optimum (%) | 0.21092 |
| Published chi-square | 0.01769 |
| Chi-square at L1 optimum | 0.00493 |
| Chi-square at chi-square optimum | 9.511e-05 |
| L1 optimum distance from published point | 0.00016102 |
| Chi-square optimum distance from published point | 0.00142 |
| Distance between deterministic optima | 0.00138 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00684 |
| Minimum bulk ESS | 1299.95088 |
| Minimum tail ESS | 1537.53989 |
| Mean acceptance rate | 0.01177 |
| Minimum sampled relative L1 (%) | 0.2167 |
| Maximum absolute parameter correlation | 0.94718 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18.57655 | [17.92198, 19.53048] | 0.04329 |
| std | 6.59331 | [6.02729, 6.97078] | 0.07155 |
| p10 | 11.2279 | [10.33321, 12.61623] | 0.10167 |
| p25 | 13.82592 | [12.937, 15.15089] | 0.08006 |
| p50 | 17.48652 | [16.69084, 18.62519] | 0.05531 |
| p75 | 22.12691 | [21.51233, 22.85589] | 0.03036 |
| p90 | 27.28459 | [26.82985, 27.64938] | 0.01502 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
