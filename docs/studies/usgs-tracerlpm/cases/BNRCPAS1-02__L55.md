:orphan:

# BNRCPAS1-02__L55

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** qualified.

## Identity

| Field | Value |
|---|---|
| Study area | BNRCPAS1 |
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
| c2__mean_age | [0.01, 26153] | 8717.59821 | 8716.11714 | 8716.11714 | 8726.1861 | [8456.9167, 9027.40492] | 0.03269 |
| fraction_component_1 | [0, 1] | 0.04334 | 0.04338 | 0.04338 | 0.04335 | [0.04213, 0.04458] | 0.02819 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 0.13793 | 0.00138 | 0.13793 | 0.13782 | 0.13793 | 0.13793 | -9.6589e-13 |
| 14C | 24.74397 | 1.2372 | 24.74397 | 24.73894 | 24.74397 | 24.74397 | -2.2973e-14 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 0.10279 |
| Relative L1 at L1 optimum (%) | 1.0808e-12 |
| Relative L1 at chi-square optimum (%) | 3.2305e-12 |
| Published chi-square | 0.00682 |
| Chi-square at L1 optimum | 9.3348e-25 |
| Chi-square at chi-square optimum | 4.1745e-25 |
| L1 optimum distance from published point | 4.7366e-05 |
| Chi-square optimum distance from published point | 4.7366e-05 |
| Distance between deterministic optima | 8.1695e-15 |
| Classification | point publié proche du minimum commun |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.00692 |
| Minimum bulk ESS | 1702.66896 |
| Minimum tail ESS | 1782.33228 |
| Mean acceptance rate | 0.01263 |
| Minimum sampled relative L1 (%) | 0.04071 |
| Maximum absolute parameter correlation | 0.06115 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 8351.57935 | [8087.77103, 8636.11835] | 0.03283 |
| std | 2146.18648 | [2072.33088, 2224.49706] | 0.03545 |
| p10 | 6938.62308 | [6718.82193, 7174.44818] | 0.03283 |
| p25 | 7735.67239 | [7493.45198, 7999.72336] | 0.03272 |
| p50 | 8571.58882 | [8305.60922, 8866.07328] | 0.03269 |
| p75 | 9455.1031 | [9162.9282, 9780.80612] | 0.03267 |
| p90 | 10313 | [9994.69183, 10668] | 0.03266 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
