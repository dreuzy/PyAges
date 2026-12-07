:orphan:

# FLORPAS1-03__L102

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | FLORPAS1 |
| LPM | BMM-DM-DM |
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
| c1__mean_age | [0.01, 100] | 9.39227 | 9.34056 | 9.34039 | 11.32447 | [8.21226, 64.57188] | 2.4884 |
| fraction_component_1 | [0, 1] | 0.25595 | 0.25709 | 0.25709 | 0.25112 | [0.15494, 0.28052] | 0.25002 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.44201 | 0.0442 | 0.44201 | 0.43929 | 0.44201 | 0.44201 | -3.7501e-10 |
| 14C | 33.75242 | 6.75048 | 33.75242 | 33.72899 | 33.75246 | 33.75242 | 7.336e-06 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.68472 |
| Relative L1 at L1 optimum (%) | 0.00014672 |
| Relative L1 at chi-square optimum (%) | 6.1766e-06 |
| Published chi-square | 0.0038 |
| Chi-square at L1 optimum | 5.3817e-11 |
| Chi-square at chi-square optimum | 7.8939e-14 |
| L1 optimum distance from published point | 0.00088458 |
| Chi-square optimum distance from published point | 0.00088414 |
| Distance between deterministic optima | 1.5358e-06 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.05578 |
| Minimum bulk ESS | 115.95099 |
| Minimum tail ESS | 309.17596 |
| Mean acceptance rate | 0.3353 |
| Minimum sampled relative L1 (%) | 0.04054 |
| Maximum absolute parameter correlation | 0.33109 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4121.06276 | [3964.91467, 4654.16756] | 0.08363 |
| std | 2474.13278 | [2100.76237, 2547.64122] | 0.09031 |
| p10 | 10.65324 | [7.85056, 62.35725] | 2.55822 |
| p25 | 81.30137 | [12.21252, 4590.06301] | 28.15359 |
| p50 | 5122.68824 | [5067.79515, 5270.41453] | 0.01978 |
| p75 | 5785.63865 | [5755.36697, 5873.64568] | 0.01022 |
| p90 | 6367.8333 | [6345.49908, 6434.02709] | 0.00695 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
