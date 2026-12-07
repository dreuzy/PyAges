:orphan:

# FLORPAS1-54__L89

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 16.82849 | 17.01232 | 16.84853 | 16.96258 | [16.54602, 17.36563] | 0.02416 |
| model_parameter_1 | [1e-06, 10] | 0.10838 | 0.10699 | 0.11204 | 0.10916 | [0.09827, 0.11966] | 0.09797 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.5047 | 0.15047 | 1.50293 | 1.48738 | 1.48258 | 1.49398 | -0.14699 |
| 3He(trit) | 3.21 | 0.642 | 3.21207 | 3.14779 | 3.21 | 3.22541 | -2.1051e-11 |
| SF6 | 4.31769 | 0.86354 | 4.33775 | 4.41034 | 4.37066 | 4.41133 | 0.06134 |
| 14C | 64.85139 | 12.97028 | 65.60828 | 65.46016 | 65.54539 | 65.48198 | 0.05351 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.17389 |
| Relative L1 at L1 optimum (%) | 3.76682 |
| Relative L1 at chi-square optimum (%) | 4.33353 |
| Published chi-square | 0.03636 |
| Chi-square at L1 optimum | 0.02823 |
| Chi-square at chi-square optimum | 0.01977 |
| L1 optimum distance from published point | 0.0013 |
| Chi-square optimum distance from published point | 0.00029524 |
| Distance between deterministic optima | 0.00121 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00517 |
| Minimum bulk ESS | 1435.6747 |
| Minimum tail ESS | 1636.85078 |
| Mean acceptance rate | 0.47593 |
| Minimum sampled relative L1 (%) | 3.54136 |
| Maximum absolute parameter correlation | 0.88264 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 16.96258 | [16.54602, 17.36563] | 0.02416 |
| std | 7.91381 | [7.65909, 8.14746] | 0.03086 |
| p10 | 8.66522 | [8.18177, 9.1679] | 0.0569 |
| p25 | 11.30872 | [10.78573, 11.82468] | 0.04594 |
| p50 | 15.32104 | [14.80388, 15.81265] | 0.03292 |
| p75 | 20.81142 | [20.39282, 21.21076] | 0.01965 |
| p90 | 27.32603 | [27.03143, 27.65459] | 0.0114 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
