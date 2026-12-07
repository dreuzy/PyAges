:orphan:

# CLOWPAS1-48__L265

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CLOWPAS1 |
| LPM | EPM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | SF6 |
| Observations | 1 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 113.67815] | 37.89272 | 38.16928 | 38.16928 | 38.17797 | [37.94276, 38.42101] | 0.00626 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| SF6 | 0.61884 | 0.43808 | 0.61884 | 0.63821 | 0.61884 | 0.61884 | -4.5617e-15 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 3.12886 |
| Relative L1 at L1 optimum (%) | 3.2292e-13 |
| Relative L1 at chi-square optimum (%) | 0 |
| Published chi-square | 0.00195 |
| Chi-square at L1 optimum | 2.0809e-29 |
| Chi-square at chi-square optimum | 0 |
| L1 optimum distance from published point | 0.00243 |
| Chi-square optimum distance from published point | 0.00243 |
| Distance between deterministic optima | 2.5004e-16 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00739 |
| Minimum bulk ESS | 1298.86892 |
| Minimum tail ESS | 1141.13835 |
| Mean acceptance rate | 0.7329 |
| Minimum sampled relative L1 (%) | 0.00066179 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 38.17797 | [37.94276, 38.42101] | 0.00626 |
| std | 7.63559 | [7.58855, 7.6842] | 0.00626 |
| p10 | 31.34686 | [31.15374, 31.54642] | 0.00626 |
| p25 | 32.739 | [32.5373, 32.94742] | 0.00626 |
| p50 | 35.83496 | [35.61419, 36.06309] | 0.00626 |
| p75 | 41.12755 | [40.87418, 41.38938] | 0.00626 |
| p90 | 48.12398 | [47.8275, 48.43034] | 0.00626 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
