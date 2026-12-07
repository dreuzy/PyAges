:orphan:

# GLACPAS1-11__L708

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | GLACPAS1 |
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
| mean_age | [0.01, 245.22962] | 81.74321 | 126.49968 | 126.32383 | 180.73593 | [134.77051, 227.80081] | 0.25737 |
| model_parameter_1 | [1e-06, 10] | 0.05477 | 0.62115 | 0.62114 | 1.92082 | [0.85149, 3.02013] | 0.56451 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 4.56113 | 0.45611 | 4.38809 | 4.39698 | 4.56113 | 4.56547 | 3.6863e-08 |
| 14C | 110 | 11 | 105.52405 | 105.70927 | 109.16154 | 109.1748 | -0.07622 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 7.49961 |
| Relative L1 at L1 optimum (%) | 0.76224 |
| Relative L1 at chi-square optimum (%) | 0.84528 |
| Published chi-square | 0.28168 |
| Chi-square at L1 optimum | 0.00581 |
| Chi-square at chi-square optimum | 0.00572 |
| L1 optimum distance from published point | 0.13513 |
| Chi-square optimum distance from published point | 0.13465 |
| Distance between deterministic optima | 0.00050708 |
| Classification | minimum commun, déplacement important |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | ordinary multi-chain Metropolis–Hastings |
| Algorithm | adaptive multi-chain Metropolis–Hastings |
| Samples per ensemble | 4794 |
| Retained draws represented here | 4794 |
| Maximum R-hat | 1.01217 |
| Minimum bulk ESS | 356.81199 |
| Minimum tail ESS | 510.90269 |
| Mean acceptance rate | 0.7061 |
| Minimum sampled relative L1 (%) | 0.77547 |
| Maximum absolute parameter correlation | 0.94225 |
| Boundary contact | True |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 180.73593 | [134.77051, 227.80081] | 0.25737 |
| std | 355.10805 | [177.18301, 557.9993] | 0.5362 |
| p10 | 15.38558 | [12.37921, 22.26764] | 0.32135 |
| p25 | 28.50896 | [23.63444, 38.12963] | 0.25422 |
| p50 | 65.69988 | [57.77587, 76.32578] | 0.14117 |
| p75 | 171.54285 | [154.20765, 185.51728] | 0.09126 |
| p90 | 436.98105 | [313.28134, 532.54993] | 0.25089 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
