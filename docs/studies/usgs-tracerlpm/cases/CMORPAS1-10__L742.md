:orphan:

# CMORPAS1-10__L742

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+14C+4He |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 248.04411] | 82.68137 | 59.76177 | 59.0602 | 62.45269 | [61.76407, 64.15427] | 0.01914 |
| model_parameter_1 | [1e-06, 10] | 0.02215 | 1.7789e-06 | 1.3889e-05 | 0.00090222 | [0.0002761, 0.0022] | 1.06543 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.74295 | 0.17429 | 1.83968 | 1.8558 | 1.74295 | 1.74271 | -2.047e-08 |
| 14C | 68.0388 | 6.80388 | 69.65034 | 69.66899 | 70.30462 | 70.98197 | 0.33302 |
| 4He | 9.4272e-09 | 1.8854e-09 | 1.5163e-08 | 1.5155e-08 | 1.0954e-08 | 1.0825e-08 | 0.80978 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 69.62926 |
| Relative L1 at L1 optimum (%) | 19.5258 |
| Relative L1 at chi-square optimum (%) | 19.17102 |
| Published chi-square | 9.70562 |
| Chi-square at L1 optimum | 0.76665 |
| Chi-square at chi-square optimum | 0.73706 |
| L1 optimum distance from published point | 0.06536 |
| Chi-square optimum distance from published point | 0.06736 |
| Distance between deterministic optima | 0.002 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.03683 |
| Minimum bulk ESS | 123.85082 |
| Minimum tail ESS | 233.08695 |
| Mean acceptance rate | 0.54773 |
| Minimum sampled relative L1 (%) | 21.49462 |
| Maximum absolute parameter correlation | 0.99706 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 62.45269 | [61.76407, 64.15427] | 0.01914 |
| std | 2.65301 | [1.45126, 4.25154] | 0.52775 |
| p10 | 59.11356 | [58.823, 59.92293] | 0.0093 |
| p25 | 60.74606 | [60.60315, 61.2194] | 0.00507 |
| p50 | 62.39639 | [61.74642, 64.01169] | 0.01815 |
| p75 | 64.20731 | [62.73796, 66.94034] | 0.03273 |
| p90 | 65.88201 | [63.634, 69.69193] | 0.04598 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
