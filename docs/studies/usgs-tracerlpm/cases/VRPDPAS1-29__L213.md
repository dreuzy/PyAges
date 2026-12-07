:orphan:

# VRPDPAS1-29__L213

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.90007 | 10.90518 | 10.89793 | 10.16307 | [7.6593, 10.92705] | 0.16077 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.63323 | 0.03633 | 3.6348 | 3.63423 | 3.63323 | 3.63465 | 1.7934e-08 |
| SF6 | 6.22347 | 1.07555 | 5.1499 | 5.2103 | 5.20916 | 5.21078 | -0.94306 |
| 14C | 68.39737 | 3.41987 | 68.95212 | 68.83481 | 68.83698 | 68.83389 | 0.12855 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 16.94694 |
| Relative L1 at L1 optimum (%) | 16.9409 |
| Relative L1 at chi-square optimum (%) | 16.94949 |
| Published chi-square | 0.90448 |
| Chi-square at L1 optimum | 0.90589 |
| Chi-square at chi-square optimum | 0.90435 |
| L1 optimum distance from published point | 5.1079e-05 |
| Chi-square optimum distance from published point | 2.1482e-05 |
| Distance between deterministic optima | 7.2561e-05 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00403 |
| Minimum bulk ESS | 2579.10744 |
| Minimum tail ESS | 3939.80093 |
| Mean acceptance rate | 0.52953 |
| Minimum sampled relative L1 (%) | 16.94144 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10.16307 | [7.6593, 10.92705] | 0.16077 |
| std | 1.43728 | [1.08319, 1.54532] | 0.16077 |
| p10 | 8.40089 | [6.33125, 9.0324] | 0.16077 |
| p25 | 9.14976 | [6.89563, 9.83757] | 0.16077 |
| p50 | 10.06261 | [7.58359, 10.81904] | 0.16077 |
| p75 | 11.06686 | [8.34043, 11.89878] | 0.16077 |
| p90 | 12.05432 | [9.08462, 12.96047] | 0.16077 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
