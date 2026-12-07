:orphan:

# COPLPAS1-37__L841

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | COPLPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 14C+4He |
| Observations | 2 |
| Free parameters | 1 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 77023] | 25674 | 23734 | 25674 | 23821 | [23595, 24246] | 0.01365 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 14C | 9.05195 | 0.9052 | 7.36177 | 7.36179 | 9.05195 | 7.36186 | -1.7662e-14 |
| 4He | 4.4212e-07 | 2.2106e-08 | 3.8906e-07 | 3.8903e-07 | 3.5962e-07 | 3.8903e-07 | -3.73214 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 30.68148 |
| Relative L1 at L1 optimum (%) | 18.66071 |
| Relative L1 at chi-square optimum (%) | 30.68101 |
| Published chi-square | 9.25563 |
| Chi-square at L1 optimum | 13.92889 |
| Chi-square at chi-square optimum | 9.25563 |
| L1 optimum distance from published point | 0.0252 |
| Chi-square optimum distance from published point | 1.1191e-06 |
| Distance between deterministic optima | 0.0252 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.00534 |
| Minimum bulk ESS | 1004.9767 |
| Minimum tail ESS | 796.92665 |
| Mean acceptance rate | 0.70707 |
| Minimum sampled relative L1 (%) | 18.6616 |
| Maximum absolute parameter correlation | — |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 23821 | [23595, 24246] | 0.01365 |
| std | 3368.85431 | [3336.88264, 3428.85543] | 0.01365 |
| p10 | 19691 | [19504, 20042] | 0.01365 |
| p25 | 21446 | [21243, 21828] | 0.01365 |
| p50 | 23586 | [23362, 24006] | 0.01365 |
| p75 | 25940 | [25694, 26402] | 0.01365 |
| p90 | 28254 | [27986, 28758] | 0.01365 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
