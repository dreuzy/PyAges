:orphan:

# OZRKPAS1-30__L184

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
| c2__mean_age | [0.01, 1.317e+05] | 43901 | 43625 | 43625 | 98325 | [71264, 1.2345e+05] | 0.26539 |
| fraction_component_1 | [0, 1] | 0.01186 | 0.01183 | 0.01183 | 0.00882 | [0.00847, 0.00965] | 0.06737 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.11912 | 0.01191 | 0.11912 | 0.11937 | 0.11912 | 0.11912 | -5.7085e-14 |
| 14C | 1.0661 | 0.21322 | 1.0661 | 1.03465 | 1.0661 | 1.0661 | -5.207e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.15372 |
| Relative L1 at L1 optimum (%) | 6.7499e-13 |
| Relative L1 at chi-square optimum (%) | 4.6979e-12 |
| Published chi-square | 0.02217 |
| Chi-square at L1 optimum | 3.2858e-27 |
| Chi-square at chi-square optimum | 5.4904e-26 |
| L1 optimum distance from published point | 0.00148 |
| Chi-square optimum distance from published point | 0.00148 |
| Distance between deterministic optima | 2.8521e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00427 |
| Minimum bulk ESS | 1653.88583 |
| Minimum tail ESS | 1613.43211 |
| Mean acceptance rate | 0.00026667 |
| Minimum sampled relative L1 (%) | 28.11146 |
| Maximum absolute parameter correlation | 0.07207 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 97448 | [70631, 1.2237e+05] | 0.26546 |
| std | 16662 | [12081, 20943] | 0.26592 |
| p10 | 80734 | [58512, 1.0139e+05] | 0.26553 |
| p25 | 88253 | [63962, 1.1082e+05] | 0.26546 |
| p50 | 97197 | [70445, 1.2204e+05] | 0.26541 |
| p75 | 1.0696e+05 | [77523, 1.3429e+05] | 0.26538 |
| p90 | 1.1654e+05 | [84465, 1.4632e+05] | 0.26538 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
