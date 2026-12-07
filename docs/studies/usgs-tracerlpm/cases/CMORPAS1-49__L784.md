:orphan:

# CMORPAS1-49__L784

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 4He |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 1.4073e+05] | 46912 | 46896 | 46896 | 46891 | [45499, 48123] | 0.02798 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 4He | 8.8725e-06 | 1.7745e-06 | 8.876e-06 | 8.8756e-06 | 8.8725e-06 | 8.8725e-06 | 0 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.03426 |
| Relative L1 at L1 optimum (%) | 0 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 2.9348e-06 |
| Chi-square at L1 optimum | 0 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00011417 |
| Chi-square optimum distance from published point | 0.00011417 |
| Distance between deterministic optima | 5.17e-17 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00593 |
| Minimum bulk ESS | 1112.85896 |
| Minimum tail ESS | 1429.8532 |
| Mean acceptance rate | 0.74 |
| Minimum sampled relative L1 (%) | 0.00027288 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 46891 | [45499, 48123] | 0.02798 |
| std | 6631.33015 | [6434.5667, 6805.66665] | 0.02798 |
| p10 | 38760 | [37610, 39779] | 0.02798 |
| p25 | 42215 | [40963, 43325] | 0.02798 |
| p50 | 46427 | [45049, 47648] | 0.02798 |
| p75 | 51060 | [49545, 52403] | 0.02798 |
| p90 | 55616 | [53966, 57079] | 0.02798 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
