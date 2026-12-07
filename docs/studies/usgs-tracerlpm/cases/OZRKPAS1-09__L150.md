:orphan:

# OZRKPAS1-09__L150

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6+14C |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| fraction_component_1 | [0, 1] | 0.4305 | 0.41217 | 0.42593 | 0.41536 | [0.40583, 0.43187] | 0.03134 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 2.02909 | 0.40582 | 2.09464 | 2.11932 | 2.02909 | 2.09685 | -1.0911e-08 |
| 14C | 79.73603 | 14.89545 | 72.59859 | 72.52439 | 71.42415 | 72.2503 | -0.55801 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 13.4912 |
| Relative L1 at L1 optimum (%) | 10.42424 |
| Relative L1 at chi-square optimum (%) | 12.72718 |
| Published chi-square | 0.28384 |
| Chi-square at L1 optimum | 0.31138 |
| Chi-square at chi-square optimum | 0.28043 |
| L1 optimum distance from published point | 0.01833 |
| Chi-square optimum distance from published point | 0.00457 |
| Distance between deterministic optima | 0.01376 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00359 |
| Minimum bulk ESS | 1263.29365 |
| Minimum tail ESS | 1208.71167 |
| Mean acceptance rate | 0.7193 |
| Minimum sampled relative L1 (%) | 10.42495 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4098.70337 | [3983.39164, 4165.24641] | 0.02218 |
| std | 3524.34149 | [3513.8597, 3539.47076] | 0.00363 |
| p10 | 13.44864 | [13.39218, 13.48284] | 0.00337 |
| p25 | 15.40273 | [15.27462, 15.48289] | 0.00676 |
| p50 | 5969.96479 | [5873.19829, 6019.21151] | 0.01223 |
| p75 | 7111.50856 | [7079.8947, 7129.08947] | 0.00346 |
| p90 | 7924.24126 | [7902.63837, 7936.35844] | 0.00213 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
