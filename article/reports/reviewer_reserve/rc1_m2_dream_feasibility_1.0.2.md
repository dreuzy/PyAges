# RC1-M2 — DREAM integration feasibility study after PyAges 1.0.2

Date: 30 November 2026

Status: initial feasibility study complete; subsequent external matched
comparison complete; integration decision closed. Neither study changed the
PyAges code or the frozen 1.0.2 article results.

## Executive decision

If the integration question is reopened for a different problem class, the
recommended variant remains **single-try DREAM(ZS)**: the
continuous-parameter algorithm with an archive of past states,
parallel-direction proposals, randomized subspace crossover, and occasional
snooker updates.

The implementation route should be a small native PyAges kernel, informed by
the published algorithm and the MIT-licensed official DREAM-Suite reference,
but built around PyAges's existing `PosteriorTarget`, target signatures, random
seed policy, result records, and diagnostics. It should not be a direct runtime
adapter to PyDREAM, SPOTPY, or the current Python distribution of DREAM-Suite.

The later matched comparison found no advantage on the representative current
PyAges targets. The present decision is therefore **NO-GO** for integration.
The route described below is retained only for reassessment if a substantially
higher-dimensional or genuinely multimodal use case is documented. It remains
a **NO-GO** for all of the following until the relevant qualification gate has
passed:

- describing DREAM as a PyAges 1.0.2 feature;
- replacing the article's archived Metropolis–Hastings results;
- claiming that DREAM is faster or more efficient for PyAges;
- enabling multi-try, Kalman, discrete, ABC, or automatic early-stopping
  variants in the first supported implementation.

## Result of the subsequent external comparison

BayesianTools 0.1.9 DREAMzs was compared with PyAges MH outside the package.
Both samplers evaluated the same versioned PyAges posterior target, with
matched observations, bounds, dispersed starts, and target-evaluation budgets.
The design used four chains, one one-parameter control, one correlated
two-parameter case, three independent runs of 2,500 transitions per chain, and
a 10,000-transition confirmation for the correlated case. The common gates
were rank-normalized split-R-hat < 1.01 and bulk and tail ESS > 300.

MH qualified in three of three short control runs and DREAMzs in two of three.
For the correlated case, MH qualified in one of three short runs and DREAMzs
in none; the median DREAMzs/MH bulk-ESS-per-evaluation ratio was 0.306. Both
samplers qualified at 10,000 transitions per chain and produced concordant
posteriors, but DREAMzs retained 52.4% of the MH bulk-ESS efficiency and took
86.5 s rather than 57.4 s. Adaptive crossover did not improve the result. The
wall times include the external R–Python bridge; ESS per target evaluation is
therefore the primary comparison.

These findings close the current integration question without claiming that
DREAM(ZS) is generally inferior. The complete evidence is retained in the
external archive
`C:\pyages-runs\reviewer-rc1-m2-dream-comparison-20261130T105000+0100`.

## Scope and evidence examined

The study inspected the current PyAges source, its 18 built-in LPMs, the
sampler-independent posterior target, MH orchestration and output contracts,
workflow configuration, diagnostic tests, and the current reviewer-response
boundary. It also inspected, at the revisions below, the three practical Python
implementation candidates:

| Candidate | Inspected revision or release | Relevant observation |
|---|---|---|
| Official DREAM-Suite | Git commit `332150c3d44897fd2d80f48942ca9e34082ef830`, 4 March 2025 | MIT-licensed, comprehensive reference containing DREAM(ZS), but distributed as example-oriented source rather than an installable Python package. |
| PyDREAM | Git commit `9beedddd511361abe6390e51f9d749a10d9392b7`, PyPI 2.0.0 | Implements DREAM(ZS)/MT-DREAM(ZS), but the latest PyPI release is from 25 March 2020 and the project is GPL-3.0. |
| SPOTPY | Git commit `315a75ab1025fce0b85de881cac39214a455fd90`, PyPI 1.6.7 | Maintained MIT package, but its `dream` implementation is the original population algorithm, not the lower-chain DREAM(ZS) design selected here. |

The local compatibility probe used Python 3.12.4, NumPy 2.1.2, and SciPy
1.14.1. PyDREAM imported, but its public `run_dream()` API has no explicit
master-seed argument and owns multiprocessing, shared state, prior objects, and
history-file behavior. DREAM-Suite compiled, but importing its example-oriented
Python entry point required packages absent from PyAges (`multiprocess`,
`statsmodels`, and `screeninfo`) and depended on working-directory path
manipulation. These observations are not a general certification or rejection
of the external projects; they establish that none is a drop-in dependency for
PyAges's supported Python 3.12–3.14 and reproducibility contracts.

The current PyAges checkout exposes one to four continuous calibration
parameters for every built-in LPM. The existing article cases are therefore
low-dimensional, although some posteriors are strongly correlated and bounded.
The sampler-independent target and diagnostic tests passed in the focused
baseline run performed for this study: `91 passed` for
`test_likelihood_target.py`, `test_mh_diagnostics.py`, and
`test_calibration_problem.py` on Python 3.12.4.

## Variant selection

| Variant | Fit to the present PyAges problem | Decision |
|---|---|---|
| Original DREAM | Supports continuous targets, but uses the current population to form differences and normally needs more chains; the SPOTPY implementation enforces at least `2 * delta + 1`. | Do not select for the first integration. |
| DREAM(ZS) | Samples proposal differences from an archive of past states, allowing about three chains in the reference design; retains parallel-direction and snooker moves for correlated or separated regions. | **Selected.** Use at least three chains and qualify four as the initial PyAges profile. |
| MT-DREAM(ZS) | Evaluates several trial proposals per chain. It targets high-dimensional, CPU-intensive models on distributed resources. | Defer. PyAges currently has one to four parameters and no demonstrated benefit that justifies multiplying forward evaluations. |
| DREAM(D) or DREAM(DZS) | Designed for discrete, non-continuous, or combinatorial parameters. | Exclude. Current LPM calibration parameters are continuous. |
| DREAM(KZS) | Adds Kalman-inspired proposals for expensive or high-dimensional inverse problems. | Exclude from the first implementation; unnecessary algorithmic and qualification surface. |
| DREAM(ABC), DREAM(LOA), or DREAM(BMA) | Changes the inferential target to approximate computation, limits of acceptability, or model averaging. | Exclude. PyAges already has an explicit likelihood-and-prior posterior target. |

The `ZS` qualifier must be present in the configuration, metadata, output
directory, and documentation. Calling the implementation only `DREAM` would
hide a scientifically material algorithm choice.

## Why DREAM(ZS) fits the architecture

### Existing reusable contracts

1. `pyages.calibration.posterior.PosteriorTarget` already evaluates a complete
   bounded log posterior independently of proposal construction. Out-of-range
   points return negative infinity before a forward calculation.
2. `CalibrationProblem.clone()` and target signatures provide one isolated
   mutable LPM per evaluator while proving that every evaluator uses the same
   observations, tracer histories, LPM definition, likelihood, and bounds.
3. The rank-normalized split-R-hat, bulk ESS, tail ESS, and MCSE functions are
   sampler-independent numerically even though they currently live below the
   `methods/mh` namespace.
4. `LpmSampleTable` already defines the retained joint-row contract, including
   repeated rows after rejected proposals and recomputable concentrations.
5. Workflow staging and manifests already provide the atomic output lifecycle
   required for a new sampler.

### Required changes

The integration is moderate rather than trivial because the current managed
runner, result records, schema constants, YAML model, output paths, and user
documentation name Metropolis–Hastings explicitly. DREAM(ZS) is an interacting
population: it cannot be represented safely as several independent instances
of `MetropolisHastingsRunner`.

A clean implementation should add a sibling package such as
`pyages/calibration/methods/dream_zs/` with immutable configuration, proposal,
runner, state, and result modules. Shared MCMC diagnostics should move to a
sampler-neutral module, with compatibility re-exports left at the existing MH
path. Existing MH public names and golden trajectories should remain unchanged.

## Proposed first supported profile

The following is a qualification profile, not yet a frozen public default:

| Control | Initial profile | Reason |
|---|---|---|
| Variant | `dream_zs` | Makes the archive-based algorithm explicit. |
| Tries | one proposal per chain and generation | Gives a direct forward-evaluation budget and avoids MT-DREAM complexity. |
| Chains | four; hard minimum three | Four matches existing PyAges diagnostic practice while retaining the fewer-chain benefit of DREAM(ZS). |
| Maximum difference pairs | three, selected explicitly per proposal | Matches the reference DREAM(ZS) family; sensitivity to one versus three pairs must be tested. |
| Crossover values | up to three, never more than the parameter dimension | Supports randomized subspace moves without meaningless duplicate levels. |
| Snooker probability | `0.1` | Reference-family starting value; record acceptance separately by move type. |
| Unit jump probability | `0.2` | Periodic full differential-evolution jumps help traverse separated regions. |
| Archive initialization | stratified points within calibration bounds, with size at least `max(10*d, 3*N, 2*delta*N)` | Avoids adding a second prior implementation while providing the minimum proposal history. The posterior target still enforces the configured prior. |
| Boundary behavior | reject the proposal through the existing negative-infinity target | Preserves a clear acceptance ratio. Reflection, clipping, and folding require separate detailed-balance qualification. |
| Adaptation | explicit warm-up schedule; freeze crossover probabilities before retained production | Separates adaptation from the production sample and makes replay auditable. |
| Thinning | `1` for diagnostic and comparison runs | Preserves information; storage reduction is not a mixing remedy. |
| Termination | fixed generations/forward budget for the matched study | Prevents one method from receiving an easier stopping rule. Diagnostics qualify the completed run rather than silently truncating it. |
| Parallelism | sequential evaluation first; optional fixed-order workers later | Correctness and seed replay come before speed. Proposal random numbers must be generated centrally so worker count cannot alter trajectories. |

Every run must record the master seed, derived stream plan, initial population,
initial archive, archive update interval, archive size/history policy, crossover
probabilities before and after adaptation, jump-type counts, acceptance by chain
and jump type, rejected boundary proposals, target evaluations, retained draws,
wall time, target signature, and exact algorithm identifier.

## Dependency decision

### Direct PyDREAM dependency: no-go

PyDREAM is scientifically relevant and compact, but a direct integration would
add a GPL-3.0 dependency and its associated distribution/compliance review,
along with multiprocessing-owned random state, SciPy prior wrappers, and
implicit history files. Its latest PyPI release advertises only generic Python
3 support and was built with Python 3.6; it does not establish the PyAges
3.12–3.14 support matrix. An adapter would need to replace so much orchestration
that it would no longer reduce qualification risk.

### Direct SPOTPY dependency: no-go

SPOTPY 1.6.7 is current and MIT-licensed, but its sampler framework owns model
setup, objective evaluation, database output, convergence stopping, and chain
storage. Its documented DREAM example uses a classical Gelman–Rubin limit of
1.2, whereas PyAges uses rank-normalized split diagnostics and tighter,
configurable gates. It also does not advertise Python 3.14 support. Wrapping it
would duplicate or bypass the PyAges scientific target and artifact contracts.

### Direct DREAM-Suite dependency: no-go; reference use: go

DREAM-Suite is the most authoritative and complete implementation examined and
has the most compatible license. Its Python V2.0 tree is nevertheless a large,
example-oriented distribution with broad likelihood, plotting, diagnostic,
screen, file-I/O, and GAME-sampling responsibilities. A focused extraction of
the DREAM(ZS) transition logic, with retained MIT attribution and an explicit
mapping to the published equations, is lower risk than importing the suite as a
runtime dependency. The extracted behavior must be rewritten around a passed
`numpy.random.Generator`; global `numpy.random` state and working-directory
files are not acceptable in the PyAges kernel.

## Integration plan and gates

### Gate 1 — algorithm kernel

Create a repository-only DREAM(ZS) kernel that accepts a vector-to-log-target
callable and returns per-chain states plus transition provenance. It must pass:

- fixed-seed golden trajectories, including proposal indices and accept/reject
  decisions;
- univariate normal, correlated multivariate normal, bounded uniform, banana,
  and separated-mixture targets with known or independently generated
  references;
- edge cases for one dimension, coincident archive points, zero-length snooker
  projection, negative infinity, NaN rejection, exact bounds, and all-rejected
  populations;
- accounting identities for generations, target evaluations, accepted moves,
  rejected moves, retained states, and archive updates;
- distributional comparison with the official DREAM-Suite on common analytic
  targets. Bitwise equality is not expected across implementations.

Failure of posterior moment/quantile coverage, state invariants, deterministic
replay, or accounting is a no-go for product integration.

### Gate 2 — PyAges product integration

Bind one cloned `PosteriorTarget` to each population member, add immutable
`DREAMZSConfig` and `DREAMZSRunRecord` objects, and reuse the common diagnostics
and `LpmSampleTable` schema. Then verify:

- exact target-signature equality across evaluators;
- fixed-seed equality on Python 3.12, 3.13, and 3.14 for the sequential engine;
- unchanged MH golden outputs and public API;
- complete staged outputs, failure manifests, and no writes outside the result
  tree;
- no new mandatory runtime dependency;
- safe pooling only after the same qualification gates used for MH.

The first public exposure should be an explicit opt-in YAML/Python method named
`dream_zs`. Metropolis–Hastings remains the default until comparative evidence
supports a different choice.

### Gate 3 — matched sampler study

Use identical observations, likelihood, priors, bounds, target signatures,
initialization envelope, hardware, and requested precision. Compare at least:

1. a one-parameter exponential control, where DREAM is not expected to have a
   structural advantage;
2. shifted exponential Ploemeur, which provides the documented strong
   continuous correlation;
3. shifted inverse Gaussian with the active prior;
4. a bounded synthetic case concentrated near a calibration limit;
5. an independently specified separated-mixture target, because the current 19
   shifted-exponential cases did not show robust separated posterior groups.

Report total target evaluations and wall time including MH pilot and DREAM
adaptation, rank-normalized split-R-hat, bulk and tail ESS, MCSE, ESS per target
evaluation, ESS per second, acceptance by move type, boundary rejection,
posterior recovery, and unsuccessful seeds. Use several prespecified seeds and
publish the complete matrix, not only successful cases.

A performance claim requires a prespecified decision rule. Passing convergence
alone establishes usability, not superiority. If DREAM(ZS) is more robust on a
difficult geometry but less efficient on ordinary low-dimensional cases, the
supported conclusion should be conditional rather than a global ranking.

## Effort and risk assessment

| Area | Size | Main risk | Mitigation |
|---|---|---|---|
| Focused transition kernel | Medium | A superficially plausible adaptive MCMC implementation can sample the wrong target. | Equation-to-code mapping, analytic targets, invariant tests, and independent reference comparison. |
| Result and diagnostic reuse | Medium | MH-specific names can leak into DREAM artifacts or silently change old outputs. | New DREAM records, sampler-neutral diagnostic extraction, compatibility re-exports, unchanged MH goldens. |
| Workflow/YAML/CLI exposure | Medium | Ambiguous method selection or partial result trees. | Strict discriminated configuration and existing staged-result lifecycle. |
| Parallel evaluation | High | Mutable LPM state, pickling, and worker-dependent random order. | Defer; clone one target per evaluator and centralize proposal RNG before adding workers. |
| Matched scientific campaign | High compute, moderate code | Unfair budgets or selective reporting. | Prespecified targets, seeds, evaluation accounting, and decision rule. |

The first three areas are feasible without an architectural rewrite. Parallel
MT-DREAM and a full DREAM-Suite feature surface are deliberately outside this
decision.

## Consequences for the reviewer response

The response can now report a matched external benchmark rather than an
architecture-only feasibility argument. The supported conclusion is that
DREAMzs reached the same posterior at the long budget but did not improve
convergence, ESS per target evaluation, or wall time on the tested targets.
PyAges therefore retains MH and adds no DREAM dependency. The wording must
remain limited to the one- and two-parameter targets tested here; the archived
route can be reconsidered for a later high-dimensional or multimodal problem.

## Primary references and software sources

- ter Braak, C. J. F. and Vrugt, J. A. (2008),
  [Differential Evolution Markov Chain with snooker updater and fewer chains](https://doi.org/10.1007/s11222-008-9104-9).
- Vrugt, J. A. et al. (2009),
  [Accelerating Markov chain Monte Carlo simulation by differential evolution with self-adaptive randomized subspace sampling](https://doi.org/10.1515/IJNSNS.2009.10.3.273),
  International Journal of Nonlinear Sciences and Numerical Simulation, 10,
  273–290.
- Laloy, E. and Vrugt, J. A. (2012),
  [High-dimensional posterior exploration of hydrologic models using multiple-try DREAM(ZS) and high-performance computing](https://doi.org/10.1029/2011WR010608).
- Vrugt, J. A. (2016),
  [Markov chain Monte Carlo simulation using the DREAM software package](https://doi.org/10.1016/j.envsoft.2015.08.013).
- [Official DREAM-Suite repository](https://github.com/jaspervrugt/DREAM-Suite)
  and [author's DREAM software page](https://faculty.sites.uci.edu/jasper/software/).
- [PyDREAM repository](https://github.com/LoLab-MSM/PyDREAM) and
  [PyPI release 2.0.0](https://pypi.org/project/pydream/).
- [SPOTPY repository](https://github.com/thouska/spotpy),
  [PyPI release 1.6.7](https://pypi.org/project/spotpy/), and
  [documented DREAM workflow](https://spotpy.readthedocs.io/en/stable/Bayesian_uncertainty_analysis_with_DREAM/).

