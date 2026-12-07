:orphan:

# GLACPAS1-65__L726

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| mean_age | [0.01, 1434.25365] | 478.08455 | 479.06651 | 479.06651 | 617.42724 | [417.02708, 1017.30874] | 0.48612 |
| model_parameter_1 | [1e-06, 10] | 0.50716 | 0.50792 | 0.50792 | 0.69387 | [0.42466, 1.23725] | 0.58555 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.30094 | 0.03009 | 0.30093 | 0.30204 | 0.30094 | 0.30094 | -7.5682e-07 |
| 14C | 94.8 | 9.48 | 94.8 | 94.81226 | 94.8 | 94.8 | -4.2154e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.37904 |
| Relative L1 at L1 optimum (%) | 7.5686e-06 |
| Relative L1 at chi-square optimum (%) | 2.4916e-11 |
| Published chi-square | 0.00134 |
| Chi-square at L1 optimum | 5.7277e-13 |
| Chi-square at chi-square optimum | 4.1745e-24 |
| L1 optimum distance from published point | 0.00048707 |
| Chi-square optimum distance from published point | 0.00048707 |
| Distance between deterministic optima | 1.8448e-09 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0035 |
| Minimum bulk ESS | 1024.9475 |
| Minimum tail ESS | 1344.86273 |
| Mean acceptance rate | 0.23803 |
| Minimum sampled relative L1 (%) | 0.15354 |
| Maximum absolute parameter correlation | 0.99977 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 617.42724 | [417.02708, 1017.30874] | 0.48612 |
| std | 726.95917 | [383.71677, 1599.16735] | 0.83598 |
| p10 | 116.98988 | [109.99311, 123.44824] | 0.05751 |
| p25 | 195.22384 | [171.98326, 219.81703] | 0.12251 |
| p50 | 371.94402 | [296.01206, 469.80647] | 0.23363 |
| p75 | 746.46779 | [523.30032, 1108.42006] | 0.39193 |
| p90 | 1392.70247 | [868.64787, 2441.98279] | 0.56485 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
