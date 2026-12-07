:orphan:

# METXPAS1-47__L325

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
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
| c1__mean_age | [0.01, 100] | 18.08925 | 18.94569 | 18.84492 | 18.93916 | [18.06774, 19.99054] | 0.05076 |
| c2__mean_age | [0.01, 10080] | 3360.14194 | 3661.10124 | 3631.4849 | 3753.22699 | [2880.35024, 5043.28554] | 0.28814 |
| fraction_component_1 | [0, 1] | 0.55275 | 0.56811 | 0.56717 | 0.56904 | [0.54879, 0.59528] | 0.04085 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.28213 | 0.12821 | 1.28213 | 1.26295 | 1.28213 | 1.28213 | 4.3658e-10 |
| SF6 | 2.06778 | 0.31017 | 2.06778 | 2.10859 | 2.05846 | 2.06778 | -0.03005 |
| 14C | 91.17463 | 9.11746 | 91.17463 | 91.04605 | 91.17463 | 91.17463 | 4.6937e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.61047 |
| Relative L1 at L1 optimum (%) | 0.4508 |
| Relative L1 at chi-square optimum (%) | 4.4352e-10 |
| Published chi-square | 0.03989 |
| Chi-square at L1 optimum | 0.00090322 |
| Chi-square at chi-square optimum | 5.963e-22 |
| L1 optimum distance from published point | 0.02001 |
| Chi-square optimum distance from published point | 0.01816 |
| Distance between deterministic optima | 0.00187 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00852 |
| Minimum bulk ESS | 1007.17239 |
| Minimum tail ESS | 1562.1949 |
| Mean acceptance rate | 0.0743 |
| Minimum sampled relative L1 (%) | 0.25477 |
| Maximum absolute parameter correlation | 0.90139 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1624.05244 | [1272.67209, 2112.96112] | 0.2587 |
| std | 1880.29238 | [1447.09561, 2519.90578] | 0.28528 |
| p10 | 16.38632 | [15.69305, 17.22202] | 0.04665 |
| p25 | 18.33254 | [17.59283, 19.2217] | 0.04443 |
| p50 | 22.22532 | [21.63807, 22.95139] | 0.02955 |
| p75 | 3610.0857 | [2787.61531, 4819.53795] | 0.28142 |
| p90 | 4120.41118 | [3172.42072, 5516.27718] | 0.28442 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
