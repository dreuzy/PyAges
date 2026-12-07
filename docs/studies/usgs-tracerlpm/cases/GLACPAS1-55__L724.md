:orphan:

# GLACPAS1-55__L724

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6 |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 190.44869] | 63.4829 | 62.74069 | 62.74123 | 62.98171 | [61.14877, 65.30985] | 0.03303 |
| model_parameter_1 | [1e-06, 10] | 0.2432 | 0.23124 | 0.23124 | 0.23306 | [0.21743, 0.25479] | 0.08015 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 8.60815 | 0.86082 | 8.60816 | 8.47634 | 8.60822 | 8.60815 | 8.0859e-05 |
| SF6 | 0.68724 | 0.13745 | 0.68724 | 0.70212 | 0.68724 | 0.68724 | -1.0793e-10 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.69733 |
| Relative L1 at L1 optimum (%) | 0.00080859 |
| Relative L1 at chi-square optimum (%) | 1.3759e-08 |
| Published chi-square | 0.03518 |
| Chi-square at L1 optimum | 6.5382e-09 |
| Chi-square at chi-square optimum | 7.2336e-19 |
| L1 optimum distance from published point | 0.00288 |
| Chi-square optimum distance from published point | 0.00288 |
| Distance between deterministic optima | 2.0475e-06 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00952 |
| Minimum bulk ESS | 808.57296 |
| Minimum tail ESS | 737.15168 |
| Mean acceptance rate | 0.20943 |
| Minimum sampled relative L1 (%) | 0.0799 |
| Maximum absolute parameter correlation | 0.931 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 62.98171 | [61.14877, 65.30985] | 0.03303 |
| std | 42.94218 | [40.40249, 46.55514] | 0.07164 |
| p10 | 23.28596 | [22.9236, 23.64289] | 0.01544 |
| p25 | 33.48714 | [33.09765, 33.92591] | 0.01237 |
| p50 | 51.32835 | [50.36052, 52.53607] | 0.02119 |
| p75 | 79.4835 | [77.0825, 82.50477] | 0.03411 |
| p90 | 117.10436 | [112.46171, 123.51525] | 0.0472 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
