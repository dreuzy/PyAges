:orphan:

# BISCPAS1-25__L25

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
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
| mean_age | [0.01, 157.66694] | 52.55565 | 52.55611 | 53.02691 | 52.89143 | [51.05456, 54.85944] | 0.03597 |
| model_parameter_1 | [1e-06, 10] | 0.01342 | 0.01275 | 0.01266 | 0.0125 | [0.01087, 0.0137] | 0.11318 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.22257 | 0.52226 | 5.22257 | 5.12393 | 5.22257 | 5.22257 | 1.1468e-06 |
| 14C | 88.5998 | 17.71996 | 88.5998 | 88.85324 | 89.11367 | 88.59977 | 0.029 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 2.17485 |
| Relative L1 at L1 optimum (%) | 0.57999 |
| Relative L1 at chi-square optimum (%) | 4.596e-05 |
| Published chi-square | 0.03588 |
| Chi-square at L1 optimum | 0.00084094 |
| Chi-square at chi-square optimum | 4.551e-12 |
| L1 optimum distance from published point | 4.7222e-05 |
| Chi-square optimum distance from published point | 0.00211 |
| Distance between deterministic optima | 0.00211 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.02633 |
| Minimum bulk ESS | 214.09289 |
| Minimum tail ESS | 295.93346 |
| Mean acceptance rate | 0.4232 |
| Minimum sampled relative L1 (%) | 0.09089 |
| Maximum absolute parameter correlation | 0.29569 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 52.89143 | [51.05456, 54.85944] | 0.03597 |
| std | 8.34461 | [7.84422, 8.72343] | 0.05268 |
| p10 | 42.56294 | [41.00634, 44.82941] | 0.04491 |
| p25 | 46.887 | [45.21206, 49.06037] | 0.04104 |
| p50 | 52.23126 | [50.40048, 54.31664] | 0.03749 |
| p75 | 58.1489 | [56.17209, 60.05653] | 0.0334 |
| p90 | 64.01984 | [61.70274, 65.82081] | 0.03216 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
