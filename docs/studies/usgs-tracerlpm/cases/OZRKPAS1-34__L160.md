:orphan:

# OZRKPAS1-34__L160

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
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 18.43055 | 18.98934 | 18.99038 | 18.80238 | [2.61908, 19.81076] | 0.45717 |
| fraction_component_1 | [0, 1] | 0.08106 | 0.08239 | 0.08239 | 0.08192 | [0.04116, 0.08498] | 0.26742 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.235 | 0.02351 | 0.23501 | 0.23187 | 0.235 | 0.23501 | -2.9051e-08 |
| SF6 | 0.33493 | 0.06699 | 0.33492 | 0.33967 | 0.33493 | 0.33492 | -3.8948e-14 |
| 14C | 75.41891 | 13.53399 | 75.26681 | 75.24929 | 75.3293 | 75.32945 | -0.00662 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.97369 |
| Relative L1 at L1 optimum (%) | 0.11881 |
| Relative L1 at chi-square optimum (%) | 0.12376 |
| Published chi-square | 0.02294 |
| Chi-square at L1 optimum | 4.3834e-05 |
| Chi-square at chi-square optimum | 4.3764e-05 |
| L1 optimum distance from published point | 0.00406 |
| Chi-square optimum distance from published point | 0.00407 |
| Distance between deterministic optima | 7.5497e-06 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02027 |
| Minimum bulk ESS | 475.94586 |
| Minimum tail ESS | 512.29277 |
| Mean acceptance rate | 0.1069 |
| Minimum sampled relative L1 (%) | 0.18589 |
| Maximum absolute parameter correlation | 0.99456 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 2480.39495 | [2472.25882, 2588.97624] | 0.02353 |
| std | 821.23197 | [653.39299, 831.85326] | 0.10865 |
| p10 | 2001.39959 | [1980.86863, 2151.33762] | 0.04259 |
| p25 | 2353.60306 | [2350.18071, 2395.06486] | 0.00954 |
| p50 | 2631.38261 | [2629.67905, 2653.08691] | 0.00445 |
| p75 | 2911.79596 | [2910.6723, 2926.29659] | 0.00268 |
| p90 | 3180.33186 | [3179.4613, 3191.61468] | 0.00191 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
