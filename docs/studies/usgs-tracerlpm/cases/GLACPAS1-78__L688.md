:orphan:

# GLACPAS1-78__L688

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EPM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__model_parameter_1 | [1e-06, 161.581] | 32.1162 | 1e-06 | 1e-06 | 79.09423 | [18.31144, 141.34894] | 0.77779 |
| c2__mean_age | [0.01, 12362] | 4120.64684 | 4120.79228 | 4210.25547 | 4481.08895 | [3304.38478, 5989.20708] | 0.29957 |
| fraction_component_1 | [0, 1] | 0.66259 | 0.66502 | 0.66977 | 0.6778 | [0.65384, 0.70435] | 0.03726 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.23197 | 0.4232 | 4.29866 | 4.29907 | 4.2328 | 4.26299 | 0.00195 |
| SF6 | 5.67065 | 1.13413 | 5.2808 | 5.32398 | 5.3444 | 5.38252 | -0.28767 |
| 14C | 87 | 8.7 | 87 | 86.91115 | 87 | 87 | -2.9565e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.80111 |
| Relative L1 at L1 optimum (%) | 5.77292 |
| Relative L1 at chi-square optimum (%) | 5.81409 |
| Published chi-square | 0.11868 |
| Chi-square at L1 optimum | 0.08276 |
| Chi-square at chi-square optimum | 0.06992 |
| L1 optimum distance from published point | 0.11476 |
| Chi-square optimum distance from published point | 0.11491 |
| Distance between deterministic optima | 0.005 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00808 |
| Minimum bulk ESS | 1175.04203 |
| Minimum tail ESS | 1194.39121 |
| Mean acceptance rate | 0.0961 |
| Minimum sampled relative L1 (%) | 6.48059 |
| Maximum absolute parameter correlation | 0.33191 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1442.67634 | [1085.1731, 1887.50656] | 0.27807 |
| std | 2119.47499 | [1574.78792, 2808.77941] | 0.29111 |
| p10 | 0.49474 | [0.47838, 0.49705] | 0.01887 |
| p25 | 0.49663 | [0.48611, 0.4981] | 0.01207 |
| p50 | 0.50214 | [0.5011, 0.50873] | 0.0076 |
| p75 | 3969.08241 | [2957.75295, 5245.21041] | 0.28816 |
| p90 | 4752.07135 | [3513.21298, 6317.17429] | 0.29503 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
