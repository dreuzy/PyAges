:orphan:

# SECPPASG-C-38__L476

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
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
| mean_age | [0.01, 141.71432] | 47.23811 | 47.92576 | 48.35336 | 47.80144 | [47.52599, 48.20112] | 0.00706 |
| model_parameter_1 | [1e-06, 10] | 0.01117 | 0.00019654 | 1.1504e-06 | 0.00044752 | [8.0024e-05, 0.00155] | 1.63832 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 16.42 | 1.642 | 10.19046 | 9.90647 | 16.42 | 16.42166 | -2.4482e-08 |
| 14C | 105.17 | 21.034 | 85.77156 | 85.90556 | 101.75804 | 103.57075 | -0.16221 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 57.98568 |
| Relative L1 at L1 optimum (%) | 3.24424 |
| Relative L1 at chi-square optimum (%) | 1.53073 |
| Published chi-square | 16.57452 |
| Chi-square at L1 optimum | 0.02631 |
| Chi-square at chi-square optimum | 0.00578 |
| L1 optimum distance from published point | 0.00352 |
| Chi-square optimum distance from published point | 0.00562 |
| Distance between deterministic optima | 0.00213 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.16988 |
| Minimum bulk ESS | 24.96544 |
| Minimum tail ESS | 61.90375 |
| Mean acceptance rate | 0.0194 |
| Minimum sampled relative L1 (%) | 1.75976 |
| Maximum absolute parameter correlation | 0.21054 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 47.80144 | [47.52599, 48.20112] | 0.00706 |
| std | 1.4263 | [0.60703, 2.6498] | 0.7161 |
| p10 | 45.90124 | [44.40667, 47.39619] | 0.03256 |
| p25 | 46.74741 | [45.92326, 47.75225] | 0.01956 |
| p50 | 47.77159 | [47.48019, 48.18017] | 0.00733 |
| p75 | 48.64694 | [48.51983, 49.42601] | 0.00931 |
| p90 | 49.51648 | [48.92145, 51.13055] | 0.02231 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
