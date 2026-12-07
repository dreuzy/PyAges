:orphan:

# METXPAS1-77__L393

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
| c2__mean_age | [0.01, 1.0995e+05] | 36649 | 36646 | 36646 | 84282 | [64386, 1.0295e+05] | 0.22877 |
| fraction_component_1 | [0, 1] | 0.06329 | 0.06354 | 0.06354 | 0.02658 | [0.02588, 0.0279] | 0.03795 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.10658 | 0.01066 | 0.10658 | 0.10617 | 0.10658 | 0.10658 | 1.3021e-14 |
| 14C | 2.80844 | 0.28084 | 2.80844 | 2.80486 | 2.80844 | 2.80844 | 7.5901e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.51716 |
| Relative L1 at L1 optimum (%) | 8.8921e-13 |
| Relative L1 at chi-square optimum (%) | 8.355e-11 |
| Published chi-square | 0.00168 |
| Chi-square at L1 optimum | 5.9305e-27 |
| Chi-square at chi-square optimum | 6.9286e-23 |
| L1 optimum distance from published point | 0.00017601 |
| Chi-square optimum distance from published point | 0.00017601 |
| Distance between deterministic optima | 6.1862e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00426 |
| Minimum bulk ESS | 1542.89364 |
| Minimum tail ESS | 1572.2822 |
| Mean acceptance rate | 0 |
| Minimum sampled relative L1 (%) | 58.52054 |
| Maximum absolute parameter correlation | 0.16806 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 82049 | [62641, 1.0019e+05] | 0.2288 |
| std | 18003 | [13730, 21926] | 0.22763 |
| p10 | 68177 | [52047, 83243] | 0.22879 |
| p25 | 75175 | [57416, 91803] | 0.22871 |
| p50 | 83044 | [63434, 1.0142e+05] | 0.2287 |
| p75 | 91500 | [69896, 1.1176e+05] | 0.22875 |
| p90 | 99749 | [76198, 1.2184e+05] | 0.22878 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
