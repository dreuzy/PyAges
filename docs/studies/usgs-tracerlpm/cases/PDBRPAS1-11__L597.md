:orphan:

# PDBRPAS1-11__L597

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 100] | 12.67241 | 12.14553 | 12.11759 | 11.41766 | [10.34541, 14.61198] | 0.18684 |
| model_parameter_1 | [1e-06, 10] | 0.00533 | 1e-06 | 1e-06 | 0.04045 | [0.00637, 0.28882] | 3.49174 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.21944 | 0.32194 | 3.27217 | 3.27026 | 3.21944 | 3.2291 | 5.1728e-09 |
| SF6 | 5.59957 | 1.43596 | 4.9961 | 5.05895 | 5.17807 | 5.18437 | -0.29353 |
| 14C | 103.26135 | 20.65227 | 106.5171 | 106.32866 | 105.97733 | 105.95911 | 0.13151 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 14.20407 |
| Relative L1 at L1 optimum (%) | 10.15756 |
| Relative L1 at chi-square optimum (%) | 10.3277 |
| Published chi-square | 0.18873 |
| Chi-square at L1 optimum | 0.10346 |
| Chi-square at chi-square optimum | 0.10157 |
| L1 optimum distance from published point | 0.00374 |
| Chi-square optimum distance from published point | 0.00394 |
| Distance between deterministic optima | 0.00019763 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.22635 |
| Minimum bulk ESS | 20.60555 |
| Minimum tail ESS | 27.36346 |
| Mean acceptance rate | 0.452 |
| Minimum sampled relative L1 (%) | 10.82962 |
| Maximum absolute parameter correlation | 0.94597 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 11.41766 | [10.34541, 14.61198] | 0.18684 |
| std | 3.17771 | [1.31174, 8.91524] | 1.19638 |
| p10 | 7.44176 | [3.65464, 10.35842] | 0.45042 |
| p25 | 8.78265 | [5.31399, 11.22936] | 0.33677 |
| p50 | 10.53513 | [8.89598, 12.21799] | 0.15766 |
| p75 | 13.13942 | [11.80589, 17.07862] | 0.20065 |
| p90 | 15.68825 | [13.12241, 23.69891] | 0.33708 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
