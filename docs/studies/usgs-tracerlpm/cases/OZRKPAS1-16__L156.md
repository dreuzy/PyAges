:orphan:

# OZRKPAS1-16__L156

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 14.45876 | 14.45875 | 14.91796 | 14.39069 | [11.36642, 16.04982] | 0.16272 |
| fraction_component_1 | [0, 1] | 0.16235 | 0.16659 | 0.16539 | 0.1636 | [0.14377, 0.17531] | 0.09638 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.4953 | 0.04953 | 0.50084 | 0.49844 | 0.51146 | 0.49948 | 0.3264 |
| SF6 | 0.84263 | 0.16853 | 0.80966 | 0.82116 | 0.84263 | 0.8195 | -8.8678e-09 |
| 14C | 62.40959 | 12.48192 | 59.14767 | 59.11246 | 59.35156 | 59.33396 | -0.245 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 8.46392 |
| Relative L1 at L1 optimum (%) | 8.16394 |
| Relative L1 at chi-square optimum (%) | 8.51755 |
| Published chi-square | 0.09001 |
| Chi-square at L1 optimum | 0.16656 |
| Chi-square at chi-square optimum | 0.08669 |
| L1 optimum distance from published point | 0.003 |
| Chi-square optimum distance from published point | 0.0039 |
| Distance between deterministic optima | 0.00336 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00339 |
| Minimum bulk ESS | 1875.56622 |
| Minimum tail ESS | 2466.5749 |
| Mean acceptance rate | 0.27147 |
| Minimum sampled relative L1 (%) | 8.15298 |
| Maximum absolute parameter correlation | 0.96206 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 5355.29902 | [5281.0367, 5481.45943] | 0.01871 |
| std | 2502.83874 | [2392.91883, 2562.65885] | 0.03391 |
| p10 | 14.83192 | [12.10024, 16.34614] | 0.14313 |
| p25 | 5304.12872 | [5249.07586, 5385.24918] | 0.01284 |
| p50 | 6119.20158 | [6100.24054, 6150.02183] | 0.00407 |
| p75 | 6826.27467 | [6814.5507, 6845.59379] | 0.00227 |
| p90 | 7480.38478 | [7471.47956, 7495.11746] | 0.00158 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
