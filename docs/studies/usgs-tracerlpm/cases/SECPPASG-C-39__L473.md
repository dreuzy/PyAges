:orphan:

# SECPPASG-C-39__L473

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
| mean_age | [0.01, 128.1856] | 42.72853 | 46.30503 | 46.30523 | 44.01289 | [42.14092, 45.51937] | 0.03838 |
| model_parameter_1 | [1e-06, 10] | 0.05446 | 1e-06 | 1e-06 | 0.00196 | [0.00023996, 0.01818] | 4.57106 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 7.21 | 0.721 | 5.66261 | 5.51204 | 7.21 | 7.21072 | -5.5149e-09 |
| 14C | 161.56016 | 32.31203 | 130.05204 | 129.94104 | 160.24936 | 160.25014 | -0.04057 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 43.12114 |
| Relative L1 at L1 optimum (%) | 0.81134 |
| Relative L1 at chi-square optimum (%) | 0.82078 |
| Published chi-square | 6.50361 |
| Chi-square at L1 optimum | 0.00165 |
| Chi-square at chi-square optimum | 0.00164 |
| L1 optimum distance from published point | 0.0201 |
| Chi-square optimum distance from published point | 0.0201 |
| Distance between deterministic optima | 1.0936e-06 |
| Classification | minimum commun, déplacement modéré |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.25199 |
| Minimum bulk ESS | 17.17779 |
| Minimum tail ESS | 15.70435 |
| Mean acceptance rate | 0.26623 |
| Minimum sampled relative L1 (%) | 1.30123 |
| Maximum absolute parameter correlation | 0.90302 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 44.01289 | [42.14092, 45.51937] | 0.03838 |
| std | 2.68446 | [0.96588, 7.82724] | 1.27798 |
| p10 | 40.21313 | [33.58471, 43.79386] | 0.12694 |
| p25 | 41.87991 | [37.44202, 44.31787] | 0.08209 |
| p50 | 43.87805 | [41.67251, 45.29109] | 0.04123 |
| p75 | 45.59557 | [45.23441, 47.03363] | 0.01973 |
| p90 | 47.10351 | [46.49912, 52.30518] | 0.06163 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
