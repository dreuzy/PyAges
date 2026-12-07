:orphan:

# GLACPAS1-68__L693

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__model_parameter_1 | [1e-06, 10] | 0.14213 | 0.13616 | 0.13616 | 0.13556 | [0.13028, 0.14072] | 0.0385 |
| c2__mean_age | [0.01, 78339] | 26113 | 27899 | 27899 | 42569 | [25962, 67358] | 0.48621 |
| fraction_component_1 | [0, 1] | 0.57624 | 0.57982 | 0.57982 | 0.58387 | [0.57331, 0.59664] | 0.01998 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 6.16614 | 0.61661 | 6.16614 | 6.04876 | 6.16614 | 6.16614 | -1.8941e-12 |
| SF6 | 0.4362 | 0.08724 | 0.4362 | 0.44749 | 0.4362 | 0.4362 | -4.444e-12 |
| 14C | 72.9 | 7.29 | 72.9 | 72.87933 | 72.9 | 72.9 | -4.3675e-07 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 4.52117 |
| Relative L1 at L1 optimum (%) | 4.3676e-06 |
| Relative L1 at chi-square optimum (%) | 3.1021e-11 |
| Published chi-square | 0.05301 |
| Chi-square at L1 optimum | 1.9075e-13 |
| Chi-square at chi-square optimum | 1.7968e-24 |
| L1 optimum distance from published point | 0.01333 |
| Chi-square optimum distance from published point | 0.01333 |
| Distance between deterministic optima | 8.6202e-08 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.01229 |
| Minimum bulk ESS | 699.72031 |
| Minimum tail ESS | 1312.34213 |
| Mean acceptance rate | 0.0007 |
| Minimum sampled relative L1 (%) | 0.63903 |
| Maximum absolute parameter correlation | 0.37082 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 17692 | [10938, 27748] | 0.47506 |
| std | 21329 | [13037, 33635] | 0.48286 |
| p10 | 27.59969 | [27.25643, 27.89135] | 0.0115 |
| p25 | 40.28532 | [39.85388, 40.70234] | 0.01053 |
| p50 | 75.44444 | [72.39857, 78.24373] | 0.03874 |
| p75 | 40722 | [24909, 64117] | 0.4814 |
| p90 | 46575 | [28468, 73534] | 0.4838 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
