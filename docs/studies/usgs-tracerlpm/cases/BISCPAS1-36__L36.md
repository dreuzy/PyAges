:orphan:

# BISCPAS1-36__L36

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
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
| mean_age | [0.01, 100] | 11.44428 | 36.08393 | 11.77935 | 52.11814 | [31.48055, 72.05921] | 0.38929 |
| model_parameter_1 | [1e-06, 10] | 0.45788 | 3.54228 | 0.49079 | 6.20215 | [2.77679, 9.1043] | 0.51011 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.71473 | 0.17147 | 1.71473 | 1.70831 | 1.71473 | 1.71473 | -4.1696e-13 |
| 14C | 99.59994 | 19.91999 | 99.59994 | 99.43181 | 99.59994 | 99.59994 | 1.7373e-09 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.5432 |
| Relative L1 at L1 optimum (%) | 3.475e-08 |
| Relative L1 at chi-square optimum (%) | 8.9407e-11 |
| Published chi-square | 0.00147 |
| Chi-square at L1 optimum | 3.0182e-18 |
| Chi-square at chi-square optimum | 1.6358e-23 |
| L1 optimum distance from published point | 0.27916 |
| Chi-square optimum distance from published point | 0.00332 |
| Distance between deterministic optima | 0.27586 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01036 |
| Minimum bulk ESS | 257.80661 |
| Minimum tail ESS | 379.25677 |
| Mean acceptance rate | 0.77143 |
| Minimum sampled relative L1 (%) | 0.09096 |
| Maximum absolute parameter correlation | 0.90127 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 52.11814 | [31.48055, 72.05921] | 0.38929 |
| std | 182.75014 | [75.74095, 303.10826] | 0.62207 |
| p10 | 1.53813 | [1.28448, 2.03597] | 0.24429 |
| p25 | 3.03095 | [2.5521, 3.88266] | 0.21949 |
| p50 | 7.9689 | [6.84716, 9.55462] | 0.16988 |
| p75 | 27.25219 | [23.32255, 32.05525] | 0.16022 |
| p90 | 101.90399 | [73.29398, 125.51812] | 0.25624 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
