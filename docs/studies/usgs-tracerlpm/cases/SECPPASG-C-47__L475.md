:orphan:

# SECPPASG-C-47__L475

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | SECPPASG |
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
| mean_age | [0.01, 144.06941] | 48.02314 | 48.03418 | 48.27074 | 47.439 | [47.17474, 48.0095] | 0.0088 |
| model_parameter_1 | [1e-06, 10] | 0.00415 | 0.00285 | 1e-06 | 0.00082626 | [0.00016214, 0.00244] | 1.37603 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 15.24 | 1.524 | 14.23506 | 13.78366 | 15.24 | 15.24521 | 1.8991e-06 |
| 14C | 182.7511 | 36.55022 | 151.13687 | 151.5839 | 154.96348 | 172.28032 | -0.76026 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 26.61047 |
| Relative L1 at L1 optimum (%) | 15.20519 |
| Relative L1 at chi-square optimum (%) | 5.7637 |
| Published chi-square | 1.64031 |
| Chi-square at L1 optimum | 0.57799 |
| Chi-square at chi-square optimum | 0.08208 |
| L1 optimum distance from published point | 0.00010636 |
| Chi-square optimum distance from published point | 0.00125 |
| Distance between deterministic optima | 0.00118 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.15308 |
| Minimum bulk ESS | 26.74601 |
| Minimum tail ESS | 61.99955 |
| Mean acceptance rate | 0.03597 |
| Minimum sampled relative L1 (%) | 5.97628 |
| Maximum absolute parameter correlation | 0.50358 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 47.439 | [47.17474, 48.0095] | 0.0088 |
| std | 1.9199 | [0.85969, 3.32951] | 0.64322 |
| p10 | 44.83136 | [43.51967, 46.73308] | 0.03584 |
| p25 | 45.98227 | [45.30757, 47.26135] | 0.02124 |
| p50 | 47.38943 | [47.11659, 47.98236] | 0.00913 |
| p75 | 48.54809 | [48.36653, 49.76817] | 0.01444 |
| p90 | 49.71723 | [48.89497, 51.94825] | 0.03071 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
