:orphan:

# NACPPASGB-17__L445

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | NACPPASG |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 208.90552] | 69.63517 | 70.0268 | 1.79482 | 124.80149 | [70.02104, 186.73805] | 0.46761 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 100 | 5 | 100 | 100.22189 | 100 | 100 | 8.3003e-11 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.22189 |
| Relative L1 at L1 optimum (%) | 4.1501e-10 |
| Relative L1 at chi-square optimum (%) | 3.3217e-09 |
| Published chi-square | 0.00197 |
| Chi-square at L1 optimum | 6.8895e-21 |
| Chi-square at chi-square optimum | 4.4135e-19 |
| L1 optimum distance from published point | 0.00187 |
| Chi-square optimum distance from published point | 0.32476 |
| Distance between deterministic optima | 0.32663 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00085 |
| Minimum bulk ESS | 4682.08385 |
| Minimum tail ESS | 2904.57014 |
| Mean acceptance rate | 0.82633 |
| Minimum sampled relative L1 (%) | 0.00129 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 124.80149 | [70.02104, 186.73805] | 0.46761 |
| std | 17.6496 | [9.90247, 26.40875] | 0.46761 |
| p10 | 103.16201 | [57.88001, 154.35931] | 0.46761 |
| p25 | 112.35814 | [63.03959, 168.11931] | 0.46761 |
| p50 | 123.56782 | [69.32888, 184.89214] | 0.46761 |
| p75 | 135.89989 | [76.2479, 203.34437] | 0.46761 |
| p90 | 148.02575 | [83.05123, 221.48806] | 0.46761 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
