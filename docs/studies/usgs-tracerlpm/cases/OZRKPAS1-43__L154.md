:orphan:

# OZRKPAS1-43__L154

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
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
| c1__mean_age | [0.01, 100] | 26.91909 | 27.42545 | 27.42545 | 27.42706 | [26.84823, 27.93317] | 0.01978 |
| c2__mean_age | [0.01, 6484.97431] | 2161.6581 | 2187.46791 | 2187.468 | 2212.82749 | [1871.49293, 2668.85987] | 0.18017 |
| fraction_component_1 | [0, 1] | 0.20271 | 0.20579 | 0.20579 | 0.20554 | [0.19973, 0.21172] | 0.02915 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.52665 | 0.05266 | 0.52665 | 0.51805 | 0.52665 | 0.52665 | -5.0179e-07 |
| SF6 | 0.47123 | 0.09425 | 0.47123 | 0.48354 | 0.47123 | 0.47123 | 5.847e-12 |
| 14C | 84.3234 | 16.86468 | 84.3234 | 84.25988 | 84.3234 | 84.3234 | 6.2985e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.31902 |
| Relative L1 at L1 optimum (%) | 5.144e-06 |
| Relative L1 at chi-square optimum (%) | 2.5587e-10 |
| Published chi-square | 0.04371 |
| Chi-square at L1 optimum | 2.5183e-13 |
| Chi-square at chi-square optimum | 1.5816e-22 |
| L1 optimum distance from published point | 0.00412 |
| Chi-square optimum distance from published point | 0.00412 |
| Distance between deterministic optima | 1.098e-08 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02071 |
| Minimum bulk ESS | 744.12899 |
| Minimum tail ESS | 148.63384 |
| Mean acceptance rate | 0.08137 |
| Minimum sampled relative L1 (%) | 0.26741 |
| Maximum absolute parameter correlation | 0.93015 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1761.14709 | [1493.33136, 2106.0576] | 0.17396 |
| std | 926.79145 | [779.49606, 1121.37606] | 0.18444 |
| p10 | 27.02831 | [26.56517, 27.43822] | 0.01615 |
| p25 | 1746.30347 | [1471.04198, 2086.59407] | 0.17624 |
| p50 | 2088.77518 | [1761.64587, 2501.73057] | 0.17716 |
| p75 | 2345.44105 | [1982.40972, 2828.40495] | 0.18035 |
| p90 | 2574.78582 | [2178.5882, 3105.61224] | 0.18002 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
