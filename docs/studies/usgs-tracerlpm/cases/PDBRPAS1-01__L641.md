:orphan:

# PDBRPAS1-01__L641

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 17.24059 | 17.93305 | 17.92117 | 17.85256 | [17.08344, 18.58928] | 0.04217 |
| fraction_component_1 | [0, 1] | 0.43851 | 0.44831 | 0.44807 | 0.4467 | [0.43417, 0.46033] | 0.02929 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.37304 | 0.1373 | 1.37327 | 1.35268 | 1.37304 | 1.37253 | -3.8327e-13 |
| SF6 | 1.73214 | 0.18949 | 1.73202 | 1.76247 | 1.73214 | 1.73243 | 4.9283e-08 |
| 14C | 85.65618 | 17.13124 | 85.48655 | 85.39181 | 86.02178 | 86.00806 | 0.02134 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.54273 |
| Relative L1 at L1 optimum (%) | 0.42683 |
| Relative L1 at chi-square optimum (%) | 0.46524 |
| Published chi-square | 0.04785 |
| Chi-square at L1 optimum | 0.00045545 |
| Chi-square at chi-square optimum | 0.00043834 |
| L1 optimum distance from published point | 0.00848 |
| Chi-square optimum distance from published point | 0.0083 |
| Distance between deterministic optima | 0.00018496 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00627 |
| Minimum bulk ESS | 1785.02471 |
| Minimum tail ESS | 2043.03557 |
| Mean acceptance rate | 0.54273 |
| Minimum sampled relative L1 (%) | 0.48377 |
| Maximum absolute parameter correlation | 0.79015 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1944.4712 | [1897.38853, 1987.75479] | 0.02324 |
| std | 1769.89543 | [1765.91948, 1772.9826] | 0.002 |
| p10 | 15.88014 | [15.24408, 16.49608] | 0.03942 |
| p25 | 18.05014 | [17.36271, 18.71206] | 0.03738 |
| p50 | 2884.54739 | [2825.46097, 2929.1538] | 0.01797 |
| p75 | 3525.08012 | [3510.79508, 3537.68617] | 0.00381 |
| p90 | 3941.27128 | [3931.72093, 3949.78396] | 0.00229 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
