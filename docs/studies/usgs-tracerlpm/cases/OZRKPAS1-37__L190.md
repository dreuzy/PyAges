:orphan:

# OZRKPAS1-37__L190

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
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
| c2__mean_age | [0.01, 2.4256e+05] | 80854 | 2.4224e+05 | 1.4991e+05 | 1.5177e+05 | [85806, 2.2036e+05] | 0.44328 |
| fraction_component_1 | [0, 1] | 0.01481 | 0.01197 | 0.01474 | 0.01246 | [0.01196, 0.01368] | 0.0691 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.17555 | 0.01755 | 0.15713 | 0.15855 | 0.12818 | 0.15787 | -2.69827 |
| 14C | 1.439 | 0.25535 | 1.7852 | 1.78002 | 1.439 | 1.77225 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 33.38477 |
| Relative L1 at L1 optimum (%) | 26.98274 |
| Relative L1 at chi-square optimum (%) | 33.23164 |
| Published chi-square | 2.72183 |
| Chi-square at L1 optimum | 7.28068 |
| Chi-square at chi-square optimum | 2.71791 |
| L1 optimum distance from published point | 0.47046 |
| Chi-square optimum distance from published point | 0.20131 |
| Distance between deterministic optima | 0.26915 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00179 |
| Minimum bulk ESS | 2053.07432 |
| Minimum tail ESS | 1739.27969 |
| Mean acceptance rate | 0.0003 |
| Minimum sampled relative L1 (%) | 26.9829 |
| Maximum absolute parameter correlation | 0.00911 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 1.4983e+05 | [84717, 2.1757e+05] | 0.44335 |
| std | 27330 | [15433, 39532] | 0.44091 |
| p10 | 1.2422e+05 | [70230, 1.8039e+05] | 0.4434 |
| p25 | 1.3604e+05 | [76896, 1.9755e+05] | 0.44345 |
| p50 | 1.4992e+05 | [84754, 2.1771e+05] | 0.44342 |
| p75 | 1.6503e+05 | [93298, 2.3964e+05] | 0.44337 |
| p90 | 1.7983e+05 | [1.0167e+05, 2.6111e+05] | 0.44334 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
