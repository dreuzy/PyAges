:orphan:

# BISCPAS1-17__L17

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BISCPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 20.9313 | 18.83892 | 20.9389 | 18.87686 | [17.99919, 20.35774] | 0.06247 |
| model_parameter_1 | [1e-06, 10] | 0.0567 | 0.10191 | 0.05951 | 0.09947 | [0.07299, 0.12094] | 0.24105 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.10031 | 0.11003 | 1.1853 | 1.16851 | 1.27503 | 1.17593 | 1.58792 |
| 3He(trit) | 3.62 | 0.724 | 3.37659 | 3.30356 | 3.62 | 3.40601 | -1.2659e-10 |
| SF6 | 4.42381 | 0.88476 | 3.63724 | 3.70237 | 4.20959 | 3.70697 | -0.24212 |
| 14C | 77.91721 | 15.58344 | 78.09653 | 77.92078 | 76.97729 | 77.95418 | -0.06031 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 31.25205 |
| Relative L1 at L1 optimum (%) | 21.92797 |
| Relative L1 at chi-square optimum (%) | 29.03505 |
| Published chi-square | 1.24004 |
| Chi-square at L1 optimum | 2.58376 |
| Chi-square at chi-square optimum | 1.21605 |
| L1 optimum distance from published point | 0.01514 |
| Chi-square optimum distance from published point | 0.00020576 |
| Distance between deterministic optima | 0.01515 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0044 |
| Minimum bulk ESS | 1248.06066 |
| Minimum tail ESS | 1719.80309 |
| Mean acceptance rate | 0.6224 |
| Minimum sampled relative L1 (%) | 21.64406 |
| Maximum absolute parameter correlation | 0.9701 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 18.87686 | [17.99919, 20.35774] | 0.06247 |
| std | 8.428 | [7.76961, 8.87452] | 0.06555 |
| p10 | 9.94014 | [8.87345, 11.82088] | 0.14826 |
| p25 | 12.82787 | [11.71321, 14.76613] | 0.119 |
| p50 | 17.18531 | [16.10098, 18.98708] | 0.08397 |
| p75 | 23.06242 | [22.2045, 24.44231] | 0.04852 |
| p90 | 30.00205 | [29.50618, 30.69495] | 0.01981 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
