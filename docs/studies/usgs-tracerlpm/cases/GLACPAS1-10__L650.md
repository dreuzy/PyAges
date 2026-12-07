:orphan:

# GLACPAS1-10__L650

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | PEM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.29975 | 9.99131 | 10.23377 | 9.92853 | [8.93144, 10.78219] | 0.0932 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.49216 | 0.64922 | 6.63392 | 6.6145 | 6.68836 | 6.63031 | 0.30221 |
| SF6 | 6.12301 | 1.2246 | 5.56491 | 5.62755 | 5.70295 | 5.64364 | -0.34302 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 9.97612 |
| Relative L1 at L1 optimum (%) | 9.88237 |
| Relative L1 at chi-square optimum (%) | 9.95677 |
| Published chi-square | 0.1992 |
| Chi-square at L1 optimum | 0.20899 |
| Chi-square at chi-square optimum | 0.19851 |
| L1 optimum distance from published point | 0.00308 |
| Chi-square optimum distance from published point | 0.00065979 |
| Distance between deterministic optima | 0.00242 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00184 |
| Minimum bulk ESS | 2805.99559 |
| Minimum tail ESS | 3192.51559 |
| Mean acceptance rate | 0.72787 |
| Minimum sampled relative L1 (%) | 9.88237 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 9.92853 | [8.93144, 10.78219] | 0.0932 |
| std | 3.09517 | [2.78433, 3.36129] | 0.0932 |
| p10 | 6.53404 | [5.87784, 7.09584] | 0.0932 |
| p25 | 7.36366 | [6.62415, 7.9968] | 0.0932 |
| p50 | 9.14175 | [8.22367, 9.92776] | 0.0932 |
| p75 | 11.8935 | [10.69907, 12.91611] | 0.0932 |
| p90 | 14.75094 | [13.26955, 16.01923] | 0.0932 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
