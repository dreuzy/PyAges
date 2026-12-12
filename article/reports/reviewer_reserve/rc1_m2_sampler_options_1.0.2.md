# RC1-M2 — Bayesian sampler decision note for PyAges 1.0.2

Date: 30 November 2026

Status: closed. A matched external comparison was completed without changing
PyAges or the canonical 1.0.2 article campaign. The decision is to retain
Metropolis–Hastings and not add a DREAM implementation or dependency on the
present evidence.

## Reviewer request

<div style="color: #0000FF;">

The toolkit employs the conventional Metropolis-Hastings (M-H) algorithm,
which may suffer from low sampling efficiency. Have the authors considered
more advanced algorithms, such as DRAM or DREAM, to improve computational
efficiency and posterior exploration? Relevant references include DOI:
10.1029/2019WR025474 and https://github.com/jaspervrugt/DREAM-Suite.

</div>

## Evidence already available

The manuscript campaigns use a pilot-estimated fixed correlated Gaussian
proposal, followed by independent production chains. The retained results are
qualified with campaign-specific split-R-hat and effective-sample-size checks.
The reported chains pass those thresholds. This supports the retained samples
for the reported analyses; it does not establish sampler optimality or a
computational advantage.

The RC1-M4 post-processing also shows that the shifted-exponential posterior
is strongly correlated but forms a continuous region in the 19 tested cases.
No robust separated posterior groups were detected. This reduces the immediate
need for a sampler chosen specifically to jump among separated modes in that
benchmark, but it does not establish that such modes cannot occur in other
LPMs, datasets, or prior settings.

## External matched comparison

The comparison used BayesianTools 0.1.9 DREAMzs through an isolated external
bridge. DREAMzs and PyAges MH evaluated the same versioned posterior target,
with common observations, bounds, dispersed starting states, and
target-evaluation budgets. Four chains were used for a one-parameter control
and a correlated two-parameter case. Three independent runs used 2,500
transitions per chain, and the correlated case was extended to 10,000
transitions per chain. Qualification required rank-normalized split-R-hat <
1.01 and bulk and tail ESS > 300 for every parameter.

At the short budget, MH qualified in three of three control runs and DREAMzs
in two of three. On the correlated case, MH qualified in one of three runs and
DREAMzs in none. The median DREAMzs/MH bulk-ESS-per-evaluation ratio was 0.306
for that case. At the long budget, both samplers qualified and their posterior
means agreed to within 0.038 pooled posterior standard deviations. DREAMzs
retained 52.4% of the MH bulk-ESS efficiency and required 86.5 s, compared with
57.4 s for MH. A separate adaptive-crossover sensitivity was less favourable
than the BayesianTools package-default configuration. Wall time includes the
external R–Python bridge and is therefore secondary to ESS per target
evaluation.

The external archive preserves the starts, seeds, target hashes, manifests,
raw and processed chains, diagnostics, timing results, and PyDREAM failure
record. No DREAM code, import, option, dependency, or generated result was
added to the PyAges repository.

The external bridge source was audited clean at commit
`7bb9411e567ce2ae5498edccdaa831ff5b898846`. It has no configured remote, so
the frozen reviewer and publication evidence must include a source snapshot;
the commit identifier by itself is not a durable retrieval mechanism. This
bridge evaluates PyAges targets with external DREAM-family samplers and must
not be described as a PyTracerLab bridge or as evidence about PyTracerLab's
own DREAM implementation.

## Options considered

| Option | Potential reason to test | Main qualification needed |
|---|---|---|
| Current correlated Metropolis–Hastings | Provides the manuscript baseline and already reuses the common forward operator. | Include pilot cost, acceptance, autocorrelation, ESS per forward call, and failure cases. |
| DRAM | May improve a locally correlated random walk through adaptation and delayed rejection. | Define the adaptation schedule, delayed-rejection stages, stationarity safeguards, and complete computational cost. |
| DREAM(ZS), selected feasibility variant | Archive-based population proposals may improve exploration when scales, correlations, or separated regions are difficult. | Match the number of chains, forward evaluations, stopping rule, and requested posterior precision; do not infer efficiency from convergence alone. |
| Ensemble affine-invariant sampler | May reduce manual covariance tuning for correlated continuous parameters. | Test boundary behavior, walker count, autocorrelation, and ability to leave weakly identified ridges. |
| HMC or NUTS | Could be efficient for smooth differentiable posterior targets. | The present PyAges forward and extension contracts do not guarantee differentiability; bounds, discrete masses, mixtures, and external providers require a separate architectural feasibility audit. |
| Tempering or sequential Monte Carlo | Could help when a target has genuinely separated modes or when evidence estimates are required. | Higher cost and different outputs must be justified by a documented scientific need. |

These remain possible choices for a future problem with different geometry;
they are not features attributed to PyAges 1.0.2 and not a general ranking of
algorithms.

The earlier DREAM-specific feasibility study is recorded in
`rc1_m2_dream_feasibility_1.0.2.md`. It selects single-try DREAM(ZS) as the
appropriate first variant if a future PyAges problem justifies reopening the
integration question. The completed comparison provides no reason to activate
that route for the current problem class.

## Comparison criteria used

A sampler comparison must hold fixed the observations, likelihood, priors,
parameterization, forward operator, random-seed policy, initial-state design,
hardware, and requested precision. It should report at least:

- total forward evaluations and wall time, including pilot or adaptation;
- rank-normalized split-R-hat, bulk ESS, tail ESS, and ESS per forward call;
- acceptance and boundary diagnostics appropriate to each method;
- recovery of known synthetic targets and preservation of posterior geometry;
- ordinary correlated cases, a weakly identified ridge, a boundary case, and a
  documented difficult or unsuccessful case;
- sensitivity to the sampler's own tuning choices.

The external study applied these principles to the two prespecified targets.
Its purpose was to test whether DREAMzs showed enough benefit to justify
integration, not to select a universal winner.

## Decision and response boundary

DREAMzs did not improve the short-budget qualification rate, effective-sample
efficiency, or wall time on the tested low-dimensional targets. MH remains the
PyAges sampler and no DREAM dependency is added. The result is deliberately
scoped: it does not establish that MH is universally optimal or that DREAM(ZS)
would not help on a substantially higher-dimensional or genuinely multimodal
problem. The external bridge remains available if such a case is documented.

Compatibility problems observed with PyDREAM under NumPy 2.x and the runtime
and maintenance surface of the R–BayesianTools–reticulate comparator support
the no-integration decision, but the primary reason is the absence of a
measured sampling benefit.

