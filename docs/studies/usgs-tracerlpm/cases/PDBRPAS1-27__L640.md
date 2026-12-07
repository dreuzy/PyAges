:orphan:

# PDBRPAS1-27__L640

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 15 | 3.74174 | 7.31237 | 37.4598 | [6.86926, 40.74887] | 0.45221 |
| c2__mean_age | [0.01, 120.00366] | 40.00122 | 64.19775 | 39.46935 | 10.45853 | [5.90139, 40.71902] | 1.66456 |
| fraction_component_1 | [0, 1] | 0.5 | 0.63347 | 0.57574 | 0.51814 | [0.32761, 0.67833] | 0.33844 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.72414 | 0.57241 | 5.66801 | 5.48753 | 5.65091 | 5.72414 | -0.12792 |
| 3He(trit) | 33.8 | 6.76 | 46.20788 | 44.40563 | 33.8 | 33.8 | -3.4731e-11 |
| 14C | 117.82283 | 23.56457 | 123.85817 | 123.5007 | 102.96054 | 117.82285 | -0.63071 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 40.33013 |
| Relative L1 at L1 optimum (%) | 13.89333 |
| Relative L1 at chi-square optimum (%) | 1.8414e-05 |
| Published chi-square | 2.6903 |
| Chi-square at L1 optimum | 0.41415 |
| Chi-square at chi-square optimum | 6.5983e-13 |
| L1 optimum distance from published point | 0.15401 |
| Chi-square optimum distance from published point | 0.06236 |
| Distance between deterministic optima | 0.12527 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.21 |
| Minimum bulk ESS | 20.46488 |
| Minimum tail ESS | 19.16849 |
| Mean acceptance rate | 0.11817 |
| Minimum sampled relative L1 (%) | 0.39917 |
| Maximum absolute parameter correlation | 0.96203 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 21.2384 | [18.36563, 24.3316] | 0.14045 |
| std | 16.02478 | [14.27564, 16.69513] | 0.07549 |
| p10 | 6.66344 | [4.93217, 8.83484] | 0.29284 |
| p25 | 7.43458 | [5.62369, 9.76981] | 0.27884 |
| p50 | 10.37044 | [8.10318, 31.84871] | 1.14487 |
| p75 | 37.76963 | [31.20103, 38.42424] | 0.09562 |
| p90 | 43.24015 | [42.75716, 43.63908] | 0.0102 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
