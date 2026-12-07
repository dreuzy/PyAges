:orphan:

# METXPAS1-37__L327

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
| c1__model_parameter_1 | [1e-06, 10] | 0.80079 | 0.2266 | 0.21169 | 0.83874 | [0.2203, 5.76612] | 3.30605 |
| c2__mean_age | [0.01, 4629.56095] | 1543.18698 | 1494.82709 | 1512.71313 | 1515.4947 | [1299.52834, 1824.02589] | 0.17304 |
| fraction_component_1 | [0, 1] | 0.0777 | 0.05664 | 0.06577 | 0.05717 | [0.05203, 0.06328] | 0.09837 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.20376 | 0.02038 | 0.28761 | 0.2882 | 0.20376 | 0.23658 | 2.6174e-06 |
| SF6 | 0.51115 | 0.02968 | 0.56106 | 0.56658 | 0.41043 | 0.47657 | -3.39321 |
| 14C | 83.22787 | 8.32279 | 83.18711 | 83.17558 | 83.22787 | 83.22787 | -6.0938e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 52.34567 |
| Relative L1 at L1 optimum (%) | 19.70467 |
| Relative L1 at chi-square optimum (%) | 22.87261 |
| Published chi-square | 20.65879 |
| Chi-square at L1 optimum | 11.51385 |
| Chi-square at chi-square optimum | 3.95164 |
| L1 optimum distance from published point | 0.03582 |
| Chi-square optimum distance from published point | 0.03491 |
| Distance between deterministic optima | 0.00579 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01293 |
| Minimum bulk ESS | 501.39495 |
| Minimum tail ESS | 708.47292 |
| Mean acceptance rate | 0.0737 |
| Minimum sampled relative L1 (%) | 20.28111 |
| Maximum absolute parameter correlation | 0.58858 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1427.66298 | [1228.28407, 1716.08775] | 0.17084 |
| std | 409.5404 | [347.02258, 492.5583] | 0.17768 |
| p10 | 1179.89366 | [1015.96919, 1417.41961] | 0.17012 |
| p25 | 1334.37433 | [1146.54713, 1606.51312] | 0.17235 |
| p50 | 1483.80565 | [1273.46389, 1786.25533] | 0.1728 |
| p75 | 1638.96044 | [1405.94983, 1972.33994] | 0.17279 |
| p90 | 1788.74887 | [1534.07882, 2152.27126] | 0.1728 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
