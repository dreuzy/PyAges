:orphan:

# OZRKPAS1-07__L151

[Back to the 900-case catalogue](../cases.md)

**Final posterior status:** not qualified at the largest tested budget.

> This status means that the retained chains did not meet the
> numerical qualification gates at the largest tested budget. It is
> not, by itself, evidence that the deterministic inversion failed.

## Identity

| Field | Value |
|---|---|
| Study area | OZRKPAS1 |
| LPM | BMM-DM-DM |
| Fit type | standard_fit |
| Input variant | frozen_source |
| Tracers | 3H+3He(trit)+SF6+14C |
| Observations | 4 |
| Free parameters | 3 |
| Deterministic cohort | 705 initiaux |
| Compatibility class | Équivalence directe initiale |

## Parameter solutions and posterior intervals

| Parameter | Allowed range | Published | L1 optimum | Chi-square optimum | Posterior median | Central 75% interval | Relative half-width |
|---|---|---|---|---|---|---|---|
| c1__mean_age | [0.01, 100] | 3.71887 | 14.55817 | 81.80128 | 15.1039 | [10.98892, 81.49461] | 2.33402 |
| c2__mean_age | [0.01, 247.5474] | 82.5158 | 81.57906 | 14.37624 | 81.12991 | [14.05876, 81.89926] | 0.4181 |
| fraction_component_1 | [0, 1] | 0.31722 | 0.4744 | 0.49752 | 0.49755 | [0.4329, 0.55747] | 0.12518 |

The relative half-width is $\Delta\theta_j^{75}/|\widetilde{\theta}_j|$, where $\Delta\theta_j^{75}$ is half the width of the central 75% posterior interval.

## Tracer-level fit

| Tracer | Observed | Sigma | Archived modeled | Published reconstructed | L1 optimum | Chi-square optimum | L1 residual (sigma) |
|---|---|---|---|---|---|---|---|
| 3H | 1.62696 | 0.1627 | 1.73854 | 1.76235 | 1.62696 | 1.70763 | 8.1912e-11 |
| 3He(trit) | 8.33 | 1.666 | 7.74149 | 8.05509 | 8.33 | 7.93012 | 3.9984e-13 |
| SF6 | 3.40912 | 0.68182 | 2.46391 | 2.49364 | 2.38224 | 2.54354 | -1.50609 |
| 14C | 114.5172 | 22.90344 | 98.39703 | 98.35218 | 101.92738 | 102.09855 | -0.54969 |

## Deterministic objectives

| Quantity | Value |
|---|---|
| Published relative L1 (%) | 52.5916 |
| Relative L1 at L1 optimum (%) | 41.11555 |
| Relative L1 at chi-square optimum (%) | 45.9937 |
| Published chi-square | 3.02071 |
| Chi-square at L1 optimum | 2.57046 |
| Chi-square at chi-square optimum | 2.20915 |
| L1 optimum distance from published point | 0.11026 |
| Chi-square optimum distance from published point | 0.48925 |
| Distance between deterministic optima | 0.41892 |
| Classification | minima L1 et χ² distincts |

## Posterior diagnostics

| Quantity | Value |
|---|---|
| Final sampling stage | adaptive parallel-tempering rescue |
| Algorithm | pypesto_adaptive_parallel_tempering |
| Samples per ensemble | 4794 |
| Retained draws represented here | 10326 |
| Maximum R-hat | 1.35698 |
| Minimum bulk ESS | 15.83805 |
| Minimum tail ESS | 69.07321 |
| Mean acceptance rate | 0.0734 |
| Minimum sampled relative L1 (%) | 41.25481 |
| Maximum absolute parameter correlation | 0.99634 |
| Boundary contact | False |

## Derived travel-time quantities

| Quantity | Median | Central 75% interval | Relative half-width |
|---|---|---|---|
| mean | 48.09517 | [44.2093, 51.14974] | 0.07215 |
| std | 34.48221 | [33.21776, 36.18243] | 0.04299 |
| p10 | 12.55373 | [9.52882, 14.12483] | 0.18305 |
| p25 | 14.12459 | [10.81105, 15.87169] | 0.17914 |
| p50 | 56.30986 | [17.78109, 68.3006] | 0.44858 |
| p75 | 80.703 | [78.11953, 82.47993] | 0.02702 |
| p90 | 90.83394 | [88.89206, 92.2154] | 0.01829 |

## Interpretation boundary

The published parameters are conditional reference interpretations, not
independent measurements of groundwater age. Numerical qualification
concerns the retained Monte Carlo sample; it does not demonstrate unique
physical identification of every parameter.
