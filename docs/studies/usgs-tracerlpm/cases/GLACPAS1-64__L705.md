:orphan:

# GLACPAS1-64__L705

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
| LPM | BMM-EPM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__model_parameter_1 | [1e-06, 10] | 0.65522 | 0.33451 | 1e-06 | 1.20309 | [0.56343, 2.35737] | 0.74555 |
| c2__mean_age | [0.01, 233.61272] | 77.87091 | 85.49962 | 81.89251 | 125.89105 | [84.70423, 210.20946] | 0.49847 |
| fraction_component_1 | [0, 1] | 0.11499 | 0.18918 | 0.1619 | 0.22585 | [0.20479, 0.24746] | 0.09446 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.02821 | 0.10282 | 0.87066 | 0.88089 | 1.02821 | 1.02747 | -3.2768e-09 |
| SF6 | 0.61186 | 0.12237 | 0.34059 | 0.34585 | 0.61186 | 0.60626 | -6.6208e-09 |
| 14C | 90.1 | 9.01 | 99.87848 | 99.88646 | 100.80956 | 100.00524 | 1.18863 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 68.66606 |
| Relative L1 at L1 optimum (%) | 11.8863 |
| Relative L1 at chi-square optimum (%) | 11.98143 |
| Published chi-square | 7.95818 |
| Chi-square at L1 optimum | 1.41284 |
| Chi-square at chi-square optimum | 1.21074 |
| L1 optimum distance from published point | 0.05033 |
| Chi-square optimum distance from published point | 0.04757 |
| Distance between deterministic optima | 0.02647 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | targeted priority extension |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4000 |
| Retained draws represented here | 19206 |
| Maximum R-hat | 1.00601 |
| Minimum bulk ESS | 629.67426 |
| Minimum tail ESS | 274.94029 |
| Mean acceptance rate | — |
| Minimum sampled relative L1 (%) | 12.1853 |
| Maximum absolute parameter correlation | 0.72601 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 103.21848 | [70.97559, 168.16216] | 0.47078 |
| std | 45.70652 | [27.85236, 81.82978] | 0.59048 |
| p10 | 19.52581 | [18.86176, 20.64691] | 0.04571 |
| p25 | 92.86444 | [58.34775, 158.45681] | 0.53901 |
| p50 | 118.1187 | [79.61408, 197.40965] | 0.49863 |
| p75 | 132.92346 | [89.48599, 221.92095] | 0.49816 |
| p90 | 146.12301 | [98.40662, 243.84789] | 0.49767 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
