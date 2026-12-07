# Integrated manuscript text — discretization and parameter regimes

This file preserves the extended technical source for the discretization
results. Manuscript revision r078 uses a condensed Appendix A3--A4, while the
design details, work counts, limitations, and evidence pointers remain here and
in the [public reproducibility map](../../docs/science/reproducibility.md).
Figure and table numbers below match the compact appendix.

## Methods — continuous convolution

Placement: at the end of the presentation of the CDF–partial-first-moment
formulation, after the interval-integration equations and the reference to
Appendix A1.

We additionally evaluated the numerical behavior of the continuous
convolution operator for narrow shifted distributions. The comparison used a
closed-form analytical result for a linear tracer response, fixed-grid Simpson
integration, and a high-accuracy independent adaptive reference computed with
SciPy's `quad` routine. Adaptive quadrature evaluates the product of the tracer
response and the transit-time density at selected ages, estimates the local
integration error, and adds points where needed. Because the linearly
interpolated CFC-11 history can change slope at each input-data date, the
corresponding ages were supplied as mandatory interval limits; the adaptive
calculation then refined each interval separately. Exponential scales from
0.02 to 2 yr and minimum transit times from 20 to 25 yr were tested. A broader
qualification covered 41 parameter sets from the 12 continuous LPM families
implemented with cumulative probability and partial first moment. The complete
designs are reported in Appendices A3 and A4.

## Section 3 — numerical qualification and synthetic experiments

Placement: after the independent qualification of the forward calculations
and immediately before the first inverse benchmark. Keep the following bold
run-in heading rather than creating a numbered subsection.

All 270 forward cases passed the independent accuracy criteria (Appendix A2).
Additional discretization analyses show that the CDF–partial-first-moment
formulation remains accurate and smooth when narrow or shifted distributions
move relative to a fixed grid, whereas fixed-grid Simpson integration can
develop artificial saw-tooth oscillations as the lower support limit crosses
successive grid nodes (Appendix A3; Fig. A1). The formulation also avoids the
slow pointwise convergence associated with sharp but integrable density peaks
at distribution boundaries (Appendix A4). In these difficult regimes, it
avoids severe and irregular grid refinement during repeated evaluations.
Smooth distributions can instead be evaluated efficiently on a prepared grid,
so these results demonstrate robust numerical performance across contrasting
LPM shapes rather than a universal speed advantage.

The broader qualification showed that distribution width alone did not
determine numerical performance. At a 0.1% error target, 38 of 41 cases reached
the requested accuracy with at most 500,000 cells. Very fine grids were mainly
required when a lower support boundary moved while the density remained
non-zero or when the density formed a sharp but integrable boundary peak.
Narrow distributions with smooth internal peaks could instead be resolved with
much smaller grids (Appendix A4).

## Discussion — controlled comparisons

Placement: in the existing discussion of controlled comparisons, after the
paragraph explaining that one element of the workflow can be changed while
the others are held constant.

Controlled comparisons require the forward calculation to remain regular as
the parameters change. Optimizers and MCMC samplers may explore narrow
distributions and parameter bounds even when the final solution lies
elsewhere. Numerical errors in these regions can create artificial
irregularities or local minima in the objective function. The forward operator
should therefore remain reliable over the declared parameter domain of every
supported LPM, rather than only near the final calibrated parameters. The
shifted-exponential comparison in Appendix A3 demonstrates this requirement
for one representative difficult case. The broader comparison in Appendix A4
shows that the strongest grid sensitivity is mainly associated with a moving
lower age limit where the density remains non-zero, or with a sharp but
integrable density peak at a distribution boundary; a narrow distribution
with a smooth internal peak does not necessarily present the same difficulty.

## Appendix A. Numerical implementation, verification, and discretization of the forward operator

### A3. Effects of grid resolution and distribution position

The verification in Appendix A2 addresses agreement across classical LPMs.
Here we examine what happens when a narrow age distribution moves relative to
a fixed integration grid. Shifted-exponential distributions with scales
\(\mu\) of 0.02--2 yr and minimum transit times \(t_0\) of 20--25 yr were
tested. Two test responses were used. For a synthetic linear response, the
convolution has a closed-form analytical result. For the interpolated 2010
CFC-11 history, the independent reference was high-accuracy adaptive
Gauss–Kronrod quadrature.

The CFC-11 reference used adaptive Gauss–Kronrod quadrature through SciPy's
`quad` routine after the change of variable \(x=(\tau-t_0)/\mu\). In these
coordinates the shifted-exponential density is \(\exp(-x)\). The ages
corresponding to the CFC-11 input-data dates were supplied as mandatory
interval limits because the interpolated response can change slope at these
points. Relative and absolute quadrature tolerances were \(10^{-10}\), and the
omitted exponential-tail probability was at most \(10^{-14}\). Composite
Simpson integration used fixed regular age grids prepared once and not moved
when \(t_0\) changed.

For \(\mu=0.1\) yr, the largest absolute relative error over the tested minimum
transit times was approximately 380% with 200 intervals and 55% with 1000
intervals. The fixed-grid error followed a saw-tooth pattern as \(t_0\) passed
successive grid nodes because the set of nodes sampling the non-zero density
changed abruptly. The adaptive and CDF–partial-first-moment calculations
remained smooth, and the latter remained consistent with both references
without refining the tracer grid around the narrow distribution (Fig. A1).

![Numerical behavior of a narrow shifted-exponential distribution](../../results/shifted_exponential_discretization/figures/figure2_cfc11_prediction_regularity.png)

**Figure A1. Numerical behavior of a narrow shifted-exponential distribution
on fixed regular grids.** Panels show the CFC-11 prediction as the minimum
transit time moves, its difference from the adaptive reference, and the largest
absolute relative error across the tested minimum transit times. The fixed-grid
difference follows a saw-tooth pattern, whereas the adaptive and
CDF–partial-first-moment curves overlap at the plotted scale.

To compare repeated-evaluation costs, all tracer histories, grids, and
method-specific coefficients were prepared before timing. For \(\mu=0.1\) yr,
Table A2 reports both elapsed time and a method-level work count. The latter is
not a floating-point-operation count: a vectorized call over an array, a scalar
integrand call, and a PDF value have different costs. It nevertheless shows
how the amount of work scales as the requested fixed-grid accuracy increases.

| Largest error target | CDF–PFM calculation | Adaptive reference | Fixed-grid Simpson |
|---:|---|---|---|
| about 1% | 312 edge ages, 624 cumulative values, 311 bin contributions; 0.33 ms | mean 155 scalar integrand calls, maximum 168; 0.57 ms | 56,251 PDF values; 2.1 ms |
| about 0.1% | 312 edge ages, 624 cumulative values, 311 bin contributions; 0.33 ms | mean 155 scalar integrand calls, maximum 168; 0.68 ms | 625,001 PDF values; 23 ms |
| about 0.01% | 312 edge ages, 624 cumulative values, 311 bin contributions; 0.33 ms | mean 155 scalar integrand calls, maximum 168; 0.65 ms | 5,000,001 PDF values; 186 ms |

**Table A2. Method-level work and repeated-evaluation time for
\(\mu=0.1\) yr.** The 624 cumulative values in the
CDF–partial-first-moment calculation are the CDF and partial first moment
evaluated together at 312 ages. Simpson uses one more PDF value than its number
of intervals. Adaptive counts are means over the tested minimum transit times;
their maximum is also reported. Preparation is excluded for all three methods.

On the test machine, these measurements corresponded to time ratios of about
6, 70, and 570 relative to the CDF–partial-first-moment calculation as the
largest fixed-grid error decreased from 1% to 0.01%. The adaptive calculation
took about twice as long. These timings depend on the tested implementations
and hardware and are reported only as an indication of the potential gains
when a conventional grid would otherwise need to be very fine. They are not
general speedup factors. The comparison concerns integration strategies and
does not rank PyAges against other software packages.

### A4. Numerical performance across continuous LPM families

To assess whether the shifted-exponential behavior extended to other models,
the analysis covered 41 parameter sets from all 12 continuous built-in LPM
families with cumulative probability and partial first moment. The cases
included moving and fixed boundaries, smooth internal peaks, heavy tails, and
sharp but integrable density peaks at distribution boundaries. At a 0.1% error
target, 38 cases reached the requested accuracy with at most 500,000 cells. A
U-shaped beta distribution, a Weibull distribution with shape 0.5, and a broad
generalized-gamma distribution did not reach the target at that resolution.

Very fine regular grids were mainly required when changing a parameter moved a
boundary where the density remained non-zero or when the density formed a
sharp but integrable boundary peak. In these cases, pointwise sampling either
changed abruptly with grid alignment or converged slowly. Conversely, narrow
inverse-Gaussian and lognormal cases with smooth internal peaks reached the
target with 500 cells. The CDF–partial-first-moment formulation therefore
maintained controlled accuracy without distribution-specific grid refinement
across these contrasting shapes; its benefit was greatest in the difficult
regimes above rather than universal.

Together, Appendix A shows that the production grid follows an explicit
tracer-response criterion, the forward values pass an independent 270-case
contract, and the CDF–partial-first-moment formulation retains controlled
accuracy when regular-grid calculations become highly sensitive to resolution
or alignment. Detailed configurations and case-level outputs remain available
in the public documentation and reproducibility archive.

## Evidence and reproducibility — not part of the manuscript

The extra convergence and time-series figures remain archived with the
qualification results and are not included in the retained manuscript text.
The same applies to the first-order Simpson extrapolation to \(10^{-10}\).

Primary evidence for Appendix A3:

- `results/shifted_exponential_discretization/REPORT.md`
- `results/shifted_exponential_discretization/regularity_summary.csv`
- `results/shifted_exponential_discretization/same_tolerance_costs.csv`
- `results/shifted_exponential_discretization/pyages_hot_path_audit.csv`
- `results/shifted_exponential_discretization/manifest.json`

Reproduction command:

```text
python -m scripts.qualification.benchmark_shifted_exponential_discretization --output <new-empty-output-directory>
```

Primary evidence for Appendix A4:

- `results/lpm_integration_regimes/REPORT.md`
- `results/lpm_integration_regimes/case_catalog.csv`
- `results/lpm_integration_regimes/fixed_grid_requirements.csv`
- `results/lpm_integration_regimes/gain_classification.csv`
- `results/lpm_integration_regimes/summary.json`
- `results/lpm_integration_regimes/manifest.json`

Reproduction command:

```text
python -m scripts.qualification.benchmark_lpm_integration_regimes --output <new-empty-output-directory>
```

The corresponding response to Reviewer 2, Major Comment 2, is integrated in
`article/reports/reviewer_response_draft_1.1.md`.
