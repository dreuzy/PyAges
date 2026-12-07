:orphan:

# GLACPAS1-43__L719

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| c2__mean_age | [0.01, 32610] | 10870 | 10872 | 10872 | 10881 | [10570, 11224] | 0.03003 |
| fraction_component_1 | [0, 1] | 0.0155 | 0.01564 | 0.01564 | 0.01563 | [0.01519, 0.01608] | 0.02845 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.10345 | 0.01034 | 0.10345 | 0.10255 | 0.10345 | 0.10345 | -1.5427e-13 |
| 14C | 32 | 3.2 | 32 | 31.99507 | 32 | 32 | 4.2188e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.88285 |
| Relative L1 at L1 optimum (%) | 1.9646e-12 |
| Relative L1 at chi-square optimum (%) | 1.6885e-13 |
| Published chi-square | 0.00753 |
| Chi-square at L1 optimum | 2.5581e-26 |
| Chi-square at chi-square optimum | 2.4339e-28 |
| L1 optimum distance from published point | 0.00010309 |
| Chi-square optimum distance from published point | 0.00010309 |
| Distance between deterministic optima | 1.215e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00578 |
| Minimum bulk ESS | 1756.10328 |
| Minimum tail ESS | 2166.81712 |
| Mean acceptance rate | 0.00076667 |
| Minimum sampled relative L1 (%) | 0.08482 |
| Maximum absolute parameter correlation | 0.02706 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 10711 | [10407, 11048] | 0.02994 |
| std | 2037.33304 | [1977.91147, 2105.96062] | 0.03143 |
| p10 | 8885.90462 | [8634.01669, 9165.89874] | 0.02993 |
| p25 | 9743.44238 | [9466.22125, 10051] | 0.03 |
| p50 | 10743 | [10437, 11082] | 0.03001 |
| p75 | 11827 | [11490, 12200] | 0.03002 |
| p90 | 12889 | [12521, 13295] | 0.03002 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
