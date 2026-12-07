:orphan:

# CMORPAS1-21__L753

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | CMORPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C+4He |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 20.80946 | 20.61822 | 22.26999 | 20.85664 | [20.36919, 21.57665] | 0.02895 |
| model_parameter_1 | [1e-06, 10] | 0.00156 | 0.06332 | 0.05405 | 0.06134 | [0.05015, 0.07202] | 0.17824 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 5.36364 | 0.53636 | 4.97175 | 4.96519 | 5.36364 | 5.38431 | 3.6402e-07 |
| SF6 | 3.35234 | 0.74332 | 3.16492 | 3.18543 | 3.35234 | 3.01759 | -6.1287e-11 |
| 14C | 78.00026 | 7.80003 | 78.38131 | 78.33483 | 78.99352 | 80.00108 | 0.12734 |
| 4He | 4.7393e-09 | 9.4787e-10 | 3.7686e-09 | 3.761e-09 | 3.7265e-09 | 4.025e-09 | -1.06858 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 33.47868 |
| Relative L1 at L1 optimum (%) | 22.64492 |
| Relative L1 at chi-square optimum (%) | 28.0086 |
| Published chi-square | 1.66936 |
| Chi-square at L1 optimum | 1.15807 |
| Chi-square at chi-square optimum | 0.83804 |
| L1 optimum distance from published point | 0.00457 |
| Chi-square optimum distance from published point | 0.01098 |
| Distance between deterministic optima | 0.0117 |
| Classification | déplacement surtout porté par le χ² |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01918 |
| Minimum bulk ESS | 422.40445 |
| Minimum tail ESS | 445.92484 |
| Mean acceptance rate | 0.36793 |
| Minimum sampled relative L1 (%) | 22.72504 |
| Maximum absolute parameter correlation | 0.058 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 20.85664 | [20.36919, 21.57665] | 0.02895 |
| std | 7.33282 | [6.66515, 7.9438] | 0.08719 |
| p10 | 12.70869 | [12.06491, 13.69705] | 0.06421 |
| p25 | 15.59793 | [15.02256, 16.53444] | 0.04846 |
| p50 | 19.65034 | [19.20451, 20.41815] | 0.03088 |
| p75 | 24.8535 | [24.12562, 25.67067] | 0.03108 |
| p90 | 30.66189 | [29.43893, 31.80881] | 0.03865 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
