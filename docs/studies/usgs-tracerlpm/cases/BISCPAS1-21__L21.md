:orphan:

# BISCPAS1-21__L21

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 102.42582] | 34.14194 | 34.14195 | 34.08083 | 31.51792 | [25.87461, 33.77564] | 0.12534 |
| model_parameter_1 | [1e-06, 10] | 0.00178 | 0.00256 | 0.00262 | 0.01452 | [0.00559, 0.07622] | 2.43289 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.11285 | 0.11129 | 1.11405 | 1.0903 | 1.11368 | 1.11397 | 0.00743 |
| 3He(trit) | 6.62 | 1.324 | 6.59188 | 6.43516 | 6.62 | 6.59561 | -2.5977e-09 |
| 14C | 78.44885 | 15.68977 | 80.42349 | 80.12328 | 80.20124 | 80.14836 | 0.11169 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 6.95285 |
| Relative L1 at L1 optimum (%) | 2.30814 |
| Relative L1 at chi-square optimum (%) | 2.63521 |
| Published chi-square | 0.07194 |
| Chi-square at L1 optimum | 0.01253 |
| Chi-square at chi-square optimum | 0.01217 |
| L1 optimum distance from published point | 5.5325e-05 |
| Chi-square optimum distance from published point | 0.00042616 |
| Distance between deterministic optima | 0.00042204 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.30963 |
| Minimum bulk ESS | 17.17837 |
| Minimum tail ESS | 35.09142 |
| Mean acceptance rate | 0.5973 |
| Minimum sampled relative L1 (%) | 2.40755 |
| Maximum absolute parameter correlation | 0.96397 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 31.51792 | [25.87461, 33.77564] | 0.12534 |
| std | 5.34962 | [3.49764, 9.42804] | 0.55428 |
| p10 | 24.87385 | [13.91138, 28.85146] | 0.30032 |
| p25 | 27.55778 | [17.4504, 30.78009] | 0.24185 |
| p50 | 30.88652 | [22.54653, 33.01899] | 0.16953 |
| p75 | 34.72739 | [30.57622, 35.70713] | 0.07387 |
| p90 | 37.95732 | [36.81418, 38.60111] | 0.02354 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
