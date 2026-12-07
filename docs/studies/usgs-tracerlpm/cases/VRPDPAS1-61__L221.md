:orphan:

# VRPDPAS1-61__L221

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | VRPDPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 10.84527 | 10.84178 | 10.84172 | 11.43581 | [10.68849, 12.45756] | 0.07735 |
| model_parameter_1 | [1e-06, 10] | 0.21506 | 0.21084 | 0.22126 | 0.17687 | [0.1279, 0.2224] | 0.26713 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.42633 | 0.02426 | 2.42136 | 2.41256 | 2.40745 | 2.42043 | -0.77809 |
| 3He(trit) | 2.59 | 0.26 | 2.65901 | 2.62429 | 2.59 | 2.6705 | -6.8421e-08 |
| SF6 | 4.86268 | 0.29715 | 5.25203 | 5.31716 | 5.31543 | 5.32162 | 1.52364 |
| 14C | 53.81003 | 2.6905 | 54.25368 | 54.15849 | 54.15355 | 54.16221 | 0.12768 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 11.88526 |
| Relative L1 at L1 optimum (%) | 10.72703 |
| Relative L1 at chi-square optimum (%) | 13.44401 |
| Published chi-square | 2.6958 |
| Chi-square at L1 optimum | 2.94319 |
| Chi-square at chi-square optimum | 2.55766 |
| L1 optimum distance from published point | 0.00029954 |
| Chi-square optimum distance from published point | 0.00043907 |
| Distance between deterministic optima | 0.00073687 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00843 |
| Minimum bulk ESS | 1143.04277 |
| Minimum tail ESS | 1559.10702 |
| Mean acceptance rate | 0.05427 |
| Minimum sampled relative L1 (%) | 10.64826 |
| Maximum absolute parameter correlation | 0.97153 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 11.43581 | [10.68849, 12.45756] | 0.07735 |
| std | 6.78527 | [6.28588, 7.14493] | 0.0633 |
| p10 | 4.82587 | [4.05701, 6.0121] | 0.20256 |
| p25 | 6.68504 | [5.79214, 7.99296] | 0.16461 |
| p50 | 9.75209 | [8.79068, 11.08835] | 0.1178 |
| p75 | 14.33197 | [13.47655, 15.4145] | 0.06761 |
| p90 | 20.1721 | [19.64462, 20.71292] | 0.02648 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
