:orphan:

# GLACPAS1-48__L668

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6 |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 8.5764 | 8.57662 | 8.58312 | 8.96983 | [8.02094, 10.41828] | 0.13363 |
| model_parameter_1 | [1e-06, 10] | 0.32516 | 0.32694 | 0.33113 | 0.28453 | [0.16609, 0.40372] | 0.41758 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 8.89028 | 0.88903 | 8.66247 | 8.62121 | 8.62445 | 8.63073 | -0.29902 |
| 3He(trit) | 6.70238 | 1.34048 | 6.75591 | 6.68053 | 6.70238 | 6.76255 | -6.9363e-10 |
| SF6 | 5.48601 | 1.0972 | 6.04281 | 6.11254 | 6.11316 | 6.11324 | 0.57159 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 14.77307 |
| Relative L1 at L1 optimum (%) | 14.42191 |
| Relative L1 at chi-square optimum (%) | 15.25034 |
| Published chi-square | 0.41793 |
| Chi-square at L1 optimum | 0.41612 |
| Chi-square at chi-square optimum | 0.41404 |
| L1 optimum distance from published point | 0.00012633 |
| Chi-square optimum distance from published point | 0.00042504 |
| Distance between deterministic optima | 0.0002996 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00513 |
| Minimum bulk ESS | 997.74538 |
| Minimum tail ESS | 1220.19163 |
| Mean acceptance rate | 0.04047 |
| Minimum sampled relative L1 (%) | 14.40732 |
| Maximum absolute parameter correlation | 0.97174 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8.96983 | [8.02094, 10.41828] | 0.13363 |
| std | 6.74426 | [5.98466, 7.21115] | 0.09093 |
| p10 | 2.99656 | [2.18845, 4.50794] | 0.38703 |
| p25 | 4.42476 | [3.39441, 6.18498] | 0.31534 |
| p50 | 7.03049 | [5.77975, 8.95548] | 0.22585 |
| p75 | 11.34179 | [10.08844, 13.0244] | 0.12943 |
| p90 | 17.3273 | [16.51759, 18.12852] | 0.04649 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
