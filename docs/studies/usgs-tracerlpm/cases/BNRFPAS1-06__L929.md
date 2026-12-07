:orphan:

# BNRFPAS1-06__L929

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRFPAS1 |
| LPM | BMM-DM-DM |
| Fit type | median_range |
| Input variant | frozen_source |
| Tracers | 3H+14C |
| Observations | 2 |
| Free parameters | 2 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c2__mean_age | [0.01, 91067] | 30356 | 30268 | 30268 | 30479 | [29029, 32498] | 0.05692 |
| fraction_component_1 | [0, 1] | 0.13782 | 0.1377 | 0.1377 | 0.13795 | [0.13424, 0.14239] | 0.02953 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.37618 | 0.00376 | 0.37618 | 0.37651 | 0.37618 | 0.37618 | -5.9027e-14 |
| 14C | 13.45709 | 0.67285 | 13.45709 | 13.4377 | 13.45709 | 13.45709 | 3.9072e-13 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.23308 |
| Relative L1 at L1 optimum (%) | 2.0127e-12 |
| Relative L1 at chi-square optimum (%) | 9.3605e-12 |
| Published chi-square | 0.00876 |
| Chi-square at L1 optimum | 1.5615e-25 |
| Chi-square at chi-square optimum | 3.4939e-24 |
| L1 optimum distance from published point | 0.00068335 |
| Chi-square optimum distance from published point | 0.00068335 |
| Distance between deterministic optima | 2.37e-14 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.0131 |
| Minimum bulk ESS | 1638.74315 |
| Minimum tail ESS | 920.13262 |
| Mean acceptance rate | 0.00083333 |
| Minimum sampled relative L1 (%) | 0.12672 |
| Maximum absolute parameter correlation | 0.50143 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 26257 | [25072, 27868] | 0.05325 |
| std | 11256 | [10637, 12110] | 0.06542 |
| p10 | 6.46303 | [6.40273, 6.51894] | 0.00899 |
| p25 | 25732 | [24546, 27372] | 0.0549 |
| p50 | 29325 | [27948, 31241] | 0.05614 |
| p75 | 32620 | [31083, 34771] | 0.05653 |
| p90 | 35708 | [34019, 38066] | 0.05667 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
