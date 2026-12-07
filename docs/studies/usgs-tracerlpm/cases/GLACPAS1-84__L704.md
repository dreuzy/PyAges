:orphan:

# GLACPAS1-84__L704

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EMM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 16271] | 5423.65244 | 5386.04217 | 5386.04217 | 5389.16425 | [4924.98519, 5822.32158] | 0.08325 |
| fraction_component_1 | [0, 1] | 0.20498 | 0.20229 | 0.20229 | 0.20229 | [0.19641, 0.20803] | 0.02874 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 0.46053 | 0.09211 | 0.46053 | 0.46664 | 0.46053 | 0.46053 | -5.1229e-14 |
| 14C | 67 | 6.7 | 67 | 66.98366 | 67 | 67 | 5.5147e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 1.35037 |
| Relative L1 at L1 optimum (%) | 1.576e-12 |
| Relative L1 at chi-square optimum (%) | 4.1076e-13 |
| Published chi-square | 0.0044 |
| Chi-square at L1 optimum | 5.6655e-27 |
| Chi-square at chi-square optimum | 4.3321e-28 |
| L1 optimum distance from published point | 0.0025 |
| Chi-square optimum distance from published point | 0.0025 |
| Distance between deterministic optima | 4.4894e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.005 |
| Minimum bulk ESS | 1878.2665 |
| Minimum tail ESS | 2300.84691 |
| Mean acceptance rate | 0.0468 |
| Minimum sampled relative L1 (%) | 0.14429 |
| Maximum absolute parameter correlation | 0.13285 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 4307.55818 | [3947.07819, 4644.0313] | 0.0809 |
| std | 2251.20784 | [2049.95437, 2439.1867] | 0.08645 |
| p10 | 34.09538 | [32.76299, 35.58102] | 0.04133 |
| p25 | 4282.26399 | [3922.97042, 4616.63168] | 0.08099 |
| p50 | 5099.28178 | [4660.24954, 5504.93679] | 0.08282 |
| p75 | 5715.73654 | [5223.38495, 6171.73915] | 0.08296 |
| p90 | 6274.58841 | [5733.94431, 6776.62166] | 0.08309 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
