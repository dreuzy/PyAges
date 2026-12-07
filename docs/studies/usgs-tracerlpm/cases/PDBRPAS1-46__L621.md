:orphan:

# PDBRPAS1-46__L621

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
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
| mean_age | [0.01, 100] | 21.6323 | 19.41024 | 21.98455 | 19.2209 | [18.83247, 19.55607] | 0.01882 |
| model_parameter_1 | [1e-06, 10] | 0.00234 | 0.0128 | 2.1006e-06 | 0.01471 | [0.00733, 0.02412] | 0.57074 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 3.44514 | 0.34451 | 3.64767 | 3.63735 | 3.84441 | 3.35731 | 1.15893 |
| 3He(trit) | 7.41 | 1.482 | 8.64448 | 8.62145 | 7.67176 | 8.20724 | 0.17663 |
| SF6 | 3.54271 | 1.56147 | 2.98158 | 3.03859 | 3.54271 | 2.95797 | -8.8922e-11 |
| 14C | 114.34569 | 22.86914 | 112.58786 | 112.39474 | 110.92292 | 112.9315 | -0.14967 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 37.8641 |
| Relative L1 at L1 optimum (%) | 18.11523 |
| Relative L1 at chi-square optimum (%) | 31.05066 |
| Published chi-square | 1.091 |
| Chi-square at L1 optimum | 1.39672 |
| Chi-square at chi-square optimum | 0.49844 |
| L1 optimum distance from published point | 0.01573 |
| Chi-square optimum distance from published point | 0.0025 |
| Distance between deterministic optima | 0.01823 |
| Classification | déplacement surtout porté par la L1 |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00456 |
| Minimum bulk ESS | 1949.82202 |
| Minimum tail ESS | 1799.11484 |
| Mean acceptance rate | 0.5302 |
| Minimum sampled relative L1 (%) | 18.11933 |
| Maximum absolute parameter correlation | 0.19604 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 19.2209 | [18.83247, 19.55607] | 0.01882 |
| std | 3.29313 | [2.34331, 4.22505] | 0.28571 |
| p10 | 15.22906 | [14.12769, 16.43181] | 0.07565 |
| p25 | 16.89237 | [16.07644, 17.68199] | 0.04752 |
| p50 | 18.94852 | [18.49612, 19.30224] | 0.02127 |
| p75 | 21.22651 | [20.63681, 21.81061] | 0.02765 |
| p90 | 23.57448 | [22.28294, 24.78145] | 0.05299 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
