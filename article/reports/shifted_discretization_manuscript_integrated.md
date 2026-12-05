# Integrated manuscript text — discretization and parameter regimes

This file preserves the extended technical source for the discretization
results. Manuscript revision r066 uses a condensed Appendix A3--A4, while the
design details, work counts, limitations, and evidence pointers remain here and
in the [public reproducibility map](../../docs/science/reproducibility.md).
Figure and table numbers below match the compact appendix.

## Methods — continuous convolution

Placement: at the end of the presentation of the CDF–partial-first-moment
formulation, after the interval-integration equations and the reference to
Appendix A1.

We additionally evaluated the numerical behavior of the continuous
convolution operator for narrow shifted distributions. The comparison used an
exact analytical result for a linear tracer response, fixed-grid Simpson
integration, and an independent adaptive reference computed with SciPy's
`quad` routine. Adaptive quadrature evaluates the product of the tracer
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

**Numerical behavior for narrow shifted distributions.** A separate comparison
examined numerical behavior for narrow shifted-exponential distributions.
Across exponential scales from 0.02 to 2 yr, the
CDF–partial-first-moment calculation remained within the tolerance of the
analytical and adaptive references. For an exponential scale of 0.1 yr,
Simpson integration on a fixed regular grid reached errors of several hundred
percent with 200 intervals and about 50% with 1000 intervals as the minimum
transit time moved between grid nodes. Keeping the largest error over the
tested grid positions below approximately 1%, 0.1%, and 0.01% required tens of
thousands, hundreds of thousands, and several million intervals, respectively
(Fig. A1; Appendix A3).

The broader qualification showed that distribution width alone did not
determine the computational gain. At a 0.1% error target, four
accuracy-matched cases were approximately 23 to 186 times faster with the
CDF–partial-first-moment calculation than with the tested fixed-grid
implementation. Three additional cases did not reach the target with 500,000
grid cells, so their time ratios are only lower bounds. The largest fixed-grid
costs occurred for a moving lower age limit with non-zero density or an
integrable density singularity at an endpoint, whereas narrow smooth internal
peaks could be resolved with much smaller grids (Fig. A2; Appendix A4). These
implementation- and hardware-dependent timings are indicative of potential
gains, not general speedup factors.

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
shows that the largest cost reductions are mainly associated with a moving
lower age limit where the density remains non-zero, or with an integrable
endpoint singularity; a narrow distribution with a smooth internal peak does
not necessarily give the same gain.

## Appendix A. Numerical implementation, verification, and discretization of the forward operator

### A3. Numerical behavior of narrow shifted-exponential distributions

The general verification in Appendix A2 assesses the forward operator across
four classical LPM families. Here we address a different question: how the
numerical calculation behaves when most of the probability is concentrated
over a short age interval and the minimum transit time changes during
calibration. We used shifted-exponential distributions with exponential scale
\(\mu\) equal to 0.02, 0.05, 0.1, 0.25, 0.5, 1, or 2 yr and minimum transit
time \(s\) between 20 and 25 yr. The two responses were a linear function of
age, for which the convolution has an exact analytical result, and the CFC-11
input history for an observation in 2010.

The CFC-11 reference used adaptive Gauss–Kronrod quadrature through SciPy's
`quad` routine after the change of variable \(x=(\tau-s)/\mu\). In these
coordinates the shifted-exponential density is \(\exp(-x)\). The ages
corresponding to the CFC-11 input-data dates were supplied as mandatory
interval limits because the interpolated response can change slope at these
points. Relative and absolute quadrature tolerances were \(10^{-10}\), and the
omitted exponential-tail probability was at most \(10^{-14}\). Composite
Simpson integration used fixed regular age grids prepared once and not moved
when \(s\) changed.

The fixed-grid result depended strongly on the position of \(s\) between two
grid nodes. For \(\mu=0.1\) yr, the largest relative error over the tested
positions was approximately 380% with 200 intervals and 55% with 1000
intervals. The errors oscillated as \(s\) moved across the grid. The
CDF–partial-first-moment result remained consistent with the analytical and
adaptive references without refining the tracer-response grid around the
narrow distribution (Fig. A1).

![Numerical behavior of a narrow shifted-exponential distribution](../../results/shifted_exponential_discretization/figures/figure2_cfc11_prediction_regularity.png)

**Figure A1. Numerical behavior of a narrow shifted-exponential distribution
on fixed regular grids.** (a) Predicted CFC-11 concentration in 2010 for
\(\mu=0.1\) yr as the minimum transit time varies. (b) Difference from the
adaptive reference. (c) Largest relative error over the tested minimum transit
times for each exponential scale. The adaptive and
CDF–partial-first-moment curves overlap at the plotted scale. The Simpson grids
contain 200 and 1000 intervals over the 70 yr integration window and are not
adjusted as \(s\) changes.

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

### A4. Parameter regimes across continuous LPM families

We extended the analysis to 41 parameter sets from the 12 continuous built-in
LPM families that provide cumulative probability and partial first moment. The
cases included narrow and broad distributions, moving and fixed limits, smooth
internal peaks, endpoint singularities, and heavy tails. The reference
integrated the exact probability mass and first moment over each linear
tracer-response segment. The comparison used a regular midpoint grid for a
constant response, a linear response, and CFC-11. When a distribution could
move relative to the grid, seven positions within one cell were tested and the
largest error was retained.

At a 0.1% target, 38 of the 41 cases reached the requested accuracy with at
most 500,000 cells. Four accuracy-matched cases had a fixed-grid to
CDF–partial-first-moment time ratio above ten: a gamma distribution with shape
0.5 (approximately 186), a narrow shifted exponential (82), a narrow PEM
distribution (41), and a narrow moving uniform distribution (23). Three
additional cases did not reach the target at 500,000 cells: a U-shaped beta
distribution, a Weibull distribution with shape 0.5, and a broad generalized
gamma distribution. Their measured ratios, approximately 107, 97, and 57, are
lower bounds and not accuracy-matched speedups.

Distribution width alone did not predict computational benefit. The largest
fixed-grid requirements occurred when parameter changes moved a lower age
limit at which the density remained non-zero, or when pointwise PDF sampling
converged slowly near an integrable endpoint singularity. By contrast, the
narrow inverse-Gaussian and lognormal cases had smooth internal peaks, reached
the target with 500 cells, and were less expensive with the tested prepared
fixed-grid implementation. The benefit is therefore specific to distributions
and parameter regimes rather than a general ranking of integration methods
(Fig. A2).

![Dependence of repeated-evaluation cost on distribution family and parameters](../../results/lpm_integration_regimes/figures/figure3_gain_range_by_distribution.png)

**Figure A2. Dependence of repeated-evaluation cost on distribution family and
parameters at a 0.1% error target.** Each point is the time ratio between the
tested regular midpoint-grid calculation and the prepared
CDF–partial-first-moment calculation. Lines show the range across parameter
sets within a family. Open triangles denote cases for which 500,000 cells did
not reach the target, so the plotted ratios are lower bounds. Vertical lines
mark ratios of 10 and 100.

These cases do not exhaust every point in each parameter domain. The forward
implementation must nevertheless remain reliable throughout the declared
domain because an optimizer or MCMC sampler may visit difficult regimes even
when the final calibrated distribution lies elsewhere. The timings isolate
the prepared forward calculation and do not include input/output, diagnostics,
or complete calibration-workflow costs.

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
