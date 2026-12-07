:orphan:

# PDBRPAS1-44__L619

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | PDBRPAS1 |
| LPM | DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+SF6+14C |
| Observations | 3 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| mean_age | [0.01, 100] | 17.49641 | 17.23239 | 17.96425 | 82.30854 | [58.04481, 96.17193] | 0.23161 |
| model_parameter_1 | [1e-06, 10] | 0.17293 | 0.18534 | 0.18446 | 5.99759 | [3.76315, 7.4976] | 0.31133 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 2.84013 | 0.28401 | 2.8436 | 2.80965 | 2.84013 | 2.84316 | -6.7725e-08 |
| SF6 | 4.26182 | 1.30082 | 4.12497 | 4.19391 | 4.26182 | 4.12765 | 1.3389e-12 |
| 14C | 122.35155 | 24.47031 | 110.68896 | 110.44288 | 110.22971 | 110.78693 | -0.49537 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 12.39972 |
| Relative L1 at L1 optimum (%) | 9.90739 |
| Relative L1 at chi-square optimum (%) | 12.70725 |
| Published chi-square | 0.25108 |
| Chi-square at L1 optimum | 0.24539 |
| Chi-square at chi-square optimum | 0.2341 |
| L1 optimum distance from published point | 0.00206 |
| Chi-square optimum distance from published point | 0.00341 |
| Distance between deterministic optima | 0.00518 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01641 |
| Minimum bulk ESS | 247.76094 |
| Minimum tail ESS | 281.47396 |
| Mean acceptance rate | 0.7228 |
| Minimum sampled relative L1 (%) | 12.68798 |
| Maximum absolute parameter correlation | 0.92951 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 82.30854 | [58.04481, 96.17193] | 0.23161 |
| std | 285.74079 | [158.24865, 368.49928] | 0.3679 |
| p10 | 2.39024 | [2.19037, 2.80494] | 0.12856 |
| p25 | 4.70648 | [4.33951, 5.44733] | 0.11769 |
| p50 | 12.37599 | [11.60778, 13.96795] | 0.09535 |
| p75 | 43.2014 | [39.43418, 47.53951] | 0.09381 |
| p90 | 163.22126 | [130.31185, 179.61725] | 0.15104 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
