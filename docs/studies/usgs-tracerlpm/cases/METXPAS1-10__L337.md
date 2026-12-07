:orphan:

# METXPAS1-10__L337

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | METXPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 1.3319e+05] | 44396 | 44099 | 44099 | 94061 | [66930, 1.23e+05] | 0.29803 |
| fraction_component_1 | [0, 1] | 0.05411 | 0.05452 | 0.05452 | 0.01409 | [0.01369, 0.01462] | 0.03317 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.19122 | 0.01912 | 0.19122 | 0.18975 | 0.19122 | 0.19122 | -6.6768e-14 |
| 14C | 1.45081 | 0.14508 | 1.45081 | 1.41368 | 1.45081 | 1.45081 | -2.1427e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.32666 |
| Relative L1 at L1 optimum (%) | 8.8195e-13 |
| Relative L1 at chi-square optimum (%) | 5.0016e-10 |
| Published chi-square | 0.07138 |
| Chi-square at L1 optimum | 4.9171e-27 |
| Chi-square at chi-square optimum | 2.4465e-21 |
| L1 optimum distance from published point | 0.0016 |
| Chi-square optimum distance from published point | 0.0016 |
| Distance between deterministic optima | 2.4284e-13 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00706 |
| Minimum bulk ESS | 1562.71834 |
| Minimum tail ESS | 1853.78234 |
| Mean acceptance rate | 0.0003 |
| Minimum sampled relative L1 (%) | 74.25189 |
| Maximum absolute parameter correlation | 0.23243 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 92711 | [65981, 1.2126e+05] | 0.29812 |
| std | 17272 | [12296, 22620] | 0.29887 |
| p10 | 76897 | [54726, 1.0057e+05] | 0.2981 |
| p25 | 84273 | [59967, 1.102e+05] | 0.29807 |
| p50 | 92894 | [66102, 1.2148e+05] | 0.29805 |
| p75 | 1.0226e+05 | [72768, 1.3372e+05] | 0.29804 |
| p90 | 1.1144e+05 | [79295, 1.4572e+05] | 0.29804 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
