:orphan:

# CLOWPAS1-31__L297

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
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
| mean_age | [0.01, 80749] | 26916 | 0.01 | 0.01 | 61.98318 | [59.25024, 63.45564] | 0.03392 |
| model_parameter_1 | [1e-06, 10] | 0.001 | 1e-06 | 1e-06 | 4.06873 | [3.26128, 5.6495] | 0.29348 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.37618 | 0.26881 | 0.00607 | 0.006 | 3.04743 | 3.04743 | -8.66322 |
| 14C | 97.35 | 9.8 | 25.37345 | 25.36464 | 99.01077 | 99.01077 | 0.16947 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 173.83338 |
| Relative L1 at L1 optimum (%) | 45.02207 |
| Relative L1 at chi-square optimum (%) | 45.02207 |
| Published chi-square | 453.06392 |
| Chi-square at L1 optimum | 75.08008 |
| Chi-square at chi-square optimum | 75.08008 |
| L1 optimum distance from published point | 0.2357 |
| Chi-square optimum distance from published point | 0.2357 |
| Distance between deterministic optima | 0 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.13243 |
| Minimum bulk ESS | 28.8238 |
| Minimum tail ESS | 39.20963 |
| Mean acceptance rate | 0.00036667 |
| Minimum sampled relative L1 (%) | 15.51577 |
| Maximum absolute parameter correlation | 0.57872 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 61.98318 | [59.25024, 63.45564] | 0.03392 |
| std | 12.23995 | [8.92121, 14.86942] | 0.24298 |
| p10 | 51.05233 | [50.13829, 51.27005] | 0.01108 |
| p25 | 53.14199 | [52.61862, 53.35609] | 0.00694 |
| p50 | 58.16603 | [56.51296, 58.98046] | 0.02121 |
| p75 | 66.72205 | [62.68433, 69.20968] | 0.0489 |
| p90 | 77.9169 | [70.90851, 82.88219] | 0.07684 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
