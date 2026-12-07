:orphan:

# OZRKPAS1-52__L147

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| mean_age | [0.01, 100] | 28.79893 | 28.79895 | 28.5627 | 28.67809 | [27.79822, 29.59809] | 0.03138 |
| model_parameter_1 | [1e-06, 10] | 0.00576 | 0.00717 | 0.00875 | 0.00819 | [0.00264, 0.01291] | 0.62764 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.22257 | 0.22226 | 2.2214 | 2.17222 | 2.20021 | 2.22116 | -0.10059 |
| 3He(trit) | 9.33 | 1.866 | 9.34375 | 9.11635 | 9.33 | 9.34657 | -1.6202e-07 |
| 14C | 119.16534 | 23.83307 | 117.79075 | 117.45736 | 117.53391 | 117.36885 | -0.06845 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 5.9884 |
| Relative L1 at L1 optimum (%) | 2.37492 |
| Relative L1 at chi-square optimum (%) | 1.74866 |
| Published chi-square | 0.06956 |
| Chi-square at L1 optimum | 0.0148 |
| Chi-square at chi-square optimum | 0.0058 |
| L1 optimum distance from published point | 9.9931e-05 |
| Chi-square optimum distance from published point | 0.00168 |
| Distance between deterministic optima | 0.00167 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 12000 |
| Retained draws represented here | 57606 |
| Maximum R-hat | 1.00132 |
| Minimum bulk ESS | 7602.3355 |
| Minimum tail ESS | 4922.4591 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 1.55731 |
| Maximum absolute parameter correlation | 0.93457 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 28.67809 | [27.79822, 29.59809] | 0.03138 |
| std | 3.66903 | [2.15615, 4.47332] | 0.31578 |
| p10 | 24.15914 | [22.40582, 26.99455] | 0.09497 |
| p25 | 26.09968 | [24.66949, 28.19993] | 0.06763 |
| p50 | 28.44399 | [27.45469, 29.52023] | 0.03631 |
| p75 | 30.90237 | [30.35848, 31.25654] | 0.01453 |
| p90 | 33.42513 | [32.39777, 33.87282] | 0.02206 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
