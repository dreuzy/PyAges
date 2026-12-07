:orphan:

# CACBPAS1-48__L1049

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CACBPAS1 |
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
| mean_age | [0.01, 171.78591] | 57.26197 | 57.60823 | 57.60823 | 61.82198 | [2.15172, 142.03422] | 1.13133 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 88.23203 | 4.4116 | 88.23203 | 88.62578 | 88.23203 | 88.23203 | 9.6637e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.44627 |
| Relative L1 at L1 optimum (%) | 4.8319e-14 |
| Relative L1 at chi-square optimum (%) | 1.6106e-14 |
| Published chi-square | 0.00797 |
| Chi-square at L1 optimum | 9.3388e-29 |
| Chi-square at chi-square optimum | 1.0376e-29 |
| L1 optimum distance from published point | 0.00202 |
| Chi-square optimum distance from published point | 0.00202 |
| Distance between deterministic optima | 7.8593e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00396 |
| Minimum bulk ESS | 1715.18429 |
| Minimum tail ESS | 848.24334 |
| Mean acceptance rate | 0.5752 |
| Minimum sampled relative L1 (%) | 0.0026 |
| Maximum absolute parameter correlation | — |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 61.82198 | [2.15172, 142.03422] | 1.13133 |
| std | 8.74295 | [0.3043, 20.08667] | 1.13133 |
| p10 | 51.1026 | [1.77863, 117.40674] | 1.13133 |
| p25 | 55.65802 | [1.93719, 127.87269] | 1.13133 |
| p50 | 61.21087 | [2.13045, 140.63021] | 1.13133 |
| p75 | 67.31972 | [2.34307, 154.6651] | 1.13133 |
| p90 | 73.32641 | [2.55214, 168.46532] | 1.13133 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
