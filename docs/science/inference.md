# Bayesian Inference and Diagnostics

## Posterior and likelihood

PyAges combines an uncertainty-weighted Gaussian likelihood with the configured
parameter prior. Observation errors must be finite, strictly positive, and in
units matching their modeled values. They are treated as known standard
deviations; PyAges does not estimate an additional observation-error covariance
model automatically.

The exact $\chi^2$ equation, log target, objective transformations, and legacy
output labels are defined in {doc}`../scientific-methods`. That page is
normative whenever an output uses the generic word “objective.”

## Domains, calibration ranges, and priors

PyAges treats three restrictions separately. The mathematical domain states
where an LPM formula is defined. The finite calibration range states where an
optimizer or sampler is allowed to search for a particular analysis. The prior
weights values before the observations are used. A uniform prior contributes
no relative preference on its support; a normal prior remains informative.
The effective posterior support is the intersection of the calibration range
and prior support, and the calibration range must itself lie inside the
mathematical domain.

Default parameter files are starting configurations, not universal priors.
Report the mathematical domain, actual calibration range, prior family,
parameters, effective support, and coordinate transformation used by a
scientific analysis.

## Metropolis--Hastings workflow

The default stochastic method is a Gaussian random-walk
Metropolis--Hastings sampler. A production workflow may use short
proposal-tuning chains to estimate a useful move covariance, add a small
scale-aware diagonal ridge, and then keep that covariance fixed for independent
production chains. Proposal tuning improves the sampler's numerical movement;
its draws are not pooled into posterior results.

For proposal-tuning chain $c$, with $n_c$ retained parameter vectors
$\theta_{ct}$ and within-chain mean $\bar\theta_c$, PyAges estimates

```{math}
\widehat\Sigma_w =
\frac{\sum_c\sum_{t=1}^{n_c}
(\theta_{ct}-\bar\theta_c)(\theta_{ct}-\bar\theta_c)^\mathsf{T}}
{\sum_c(n_c-1)}.
```

Centering each chain separately prevents dispersion between tuning-chain means
from inflating the random-walk scale. If
$\bar v=\max(\mathrm{tr}(\widehat\Sigma_w)/d,10^{-12})$, the configured ridge
produces $\widehat\Sigma=\widehat\Sigma_w+r\bar v I$; PyAges adds the smallest
numerical diagonal correction still needed if this matrix is singular. With
`proposal_multiplier: auto`, production proposes

```{math}
\theta' = \theta + \frac{2.38}{\sqrt d}Lz,
\qquad LL^\mathsf{T}=\widehat\Sigma,
\qquad z\sim\mathcal N(0,I).
```

The covariance and multiplier are common to all production chains and are
frozen before their first transition. This is adaptation between proposal
tuning and production, not adaptation within a production Markov chain. It is also
separate from the parameter prior.

Burn-in is removed before summaries are computed. Thinning may reduce storage
but does not create independent information and must not substitute for an
effective-sample-size calculation. Random seeds, proposal settings, initial
states, and retained samples are part of the reproducibility record.

One master seed generates distinct initialization, proposal-tuning, and production
streams through a stable `SeedSequence` hierarchy. A draw added to a tuning chain
therefore cannot advance a production stream. `seed: null` realizes a
fresh root seed and records it; replay requires reusing that realized value.
Random-stream separation does not imply parallel execution: the current
workflow runner executes the chains sequentially.

The transformed-coordinate Hastings correction, strict burn-in inequality,
thinning rule, repeated-state convention, and proposal symmetries are specified
only in {doc}`../scientific-methods`.

### Optional adaptive parallel tempering

When explicitly enabled, PyAges can use pyPESTO adaptive parallel tempering as
a fallback after ordinary multi-chain MH fails required diagnostics. For the
PyAges adapter, the complete log posterior is supplied as one objective. A
temperature $T_j \geq 1$ therefore has the flattened target

```{math}
\pi_{T_j}(\theta) \propto \pi(\theta\mid y)^{1/T_j}.
```

The $T_1=1$ chain retains the intended posterior. Hotter chains can cross low
posterior-density barriers more readily, and Metropolis exchanges between
neighbouring temperatures can transfer that exploration towards the cold
chain. pyPESTO adapts the intermediate temperature ladder; PyAges supplies the
number of temperatures and hottest initial endpoint.

PyAges launches one complete tempered ensemble for each independent ordinary
chain and diagnoses only the resulting temperature-one chains. Hot chains are
auxiliary algorithmic states: they are never pooled as posterior samples.
Fallback and ordinary results use the same target fingerprint, parameter
bounds, likelihood, prior, and qualification gates. This design follows the
dynamic temperature-selection principle of Vousden et al. (2016) and uses the
pyPESTO implementation described by Schälte et al. (2023); complete references
are in {doc}`../reference/scientific-literature`.

PyAges records the adapted ladder, exchange acceptance by temperature edge,
proposal acceptance by temperature, replica visits, and complete
cold-to-hot-to-cold round trips. These quantities diagnose the transport
mechanism that motivates tempering. They are not posterior samples and do not
replace cold-chain R-hat, ESS, and MCSE qualification.

Tempering addresses separated posterior modes, not poor scientific model fit.
Passing cold-chain R-hat and ESS gates still does not prove that every mode was
found. See {doc}`../user-guide/mcmc-strategies` for activation, cost, outputs,
and the maintained backend integration test.

## Convergence criteria

PyAges preserves the `(chain, draw)` structure until diagnostics are complete.
It splits each chain into equal first and last halves, discarding the middle
draw when the retained length is odd. The reported R-hat is the larger of:

- rank-normalized split-R-hat, which detects location differences;
- folded rank-normalized split-R-hat, calculated from absolute deviations from
  the pooled split-sample median, which detects scale differences.

Bulk ESS is calculated from rank-normalized split draws. Tail ESS is the
smaller ESS of the empirical 5% and 95% quantile-indicator sequences. The ESS
calculation uses Geyer's initial-positive and initial-monotone sequence;
antithetic chains can legitimately produce ESS above the raw draw count, up to
the implemented $N\log_{10}(N)$ ceiling. These definitions follow Vehtari et
al. (2021),
[doi:10.1214/20-BA1221](https://doi.org/10.1214/20-BA1221).
The full citation and the distinction between numerical convergence and
hydrogeological adequacy are also summarized in
{doc}`../reference/scientific-literature`.

The default workflow qualification gates are:

- split-$\hat R < 1.01$ for every reported parameter or derived quantity;
- bulk ESS $\geq 300$ and tail ESS $\geq 300$ before qualified pooling.

PyAges also reports the Monte Carlo standard error of the mean,
$\mathrm{MCSE}=s/\sqrt{\mathrm{ESS}}$. It measures simulation error in the
estimated mean, not posterior spread or observation uncertainty. The generic
workflow requires a finite MCSE but has no configurable relative-MCSE gate. The
four maintained scientific example tests add the case-specific requirement
`MCSE / posterior_sd <= 0.10`.

A derived LPM quantity that is constant across all retained production draws
is reported but excluded from the ensemble gate because R-hat and ESS are not
meaningful for it. A constant native sampled parameter remains a failed
diagnostic: identical stuck chains are not evidence of convergence.

These are qualification gates used by the manuscript workflows, not proof
that the LPM is scientifically adequate. Trace plots, boundary behavior,
posterior geometry, sensitivity to initialization, and the observation fit
must still be examined. More demanding applications may require a larger ESS.

The fitted concentration columns are latent model responses evaluated at the
observations used by the likelihood. PyAges does not draw a new observation
error for each retained state, so those columns and their intervals must not be
called posterior predictive draws. Case checks using them are in-sample checks
of fitted latent predictions.

## Fit is not identifiability

An excellent tracer fit can coexist with weakly identified parameters. In the
shifted-exponential benchmark, `mu` and `shift` are often strongly negatively
correlated: changes in one compensate changes in the other, while their sum is
better constrained. Derived quantities must therefore be calculated row by row
from paired posterior samples. Summing marginal medians or independently
resampling marginal distributions destroys posterior dependence.

A concentrated posterior also does not establish model adequacy. Persistent,
tracer-specific residuals can indicate inconsistent input histories,
transformations, uncertainties, or LPM structure even when MCMC convergence is
excellent.

## Exploratory posterior-shape screen

The shifted-exponential manuscript benchmark adds a reproducible screen for a
specific equifinality question: does the $\mu$--$t_0$ trade-off form a
continuous ridge, or do stable separated modes appear? This screen supplements
R-hat, ESS, trace, and joint-posterior checks; it is not a formal test of
unimodality.

For each marginal, the reference Gaussian kernel-density estimate uses Scott's
bandwidth. Multipliers 0.75, 1.0, and 1.5 define the reasonable smoothing
range; 0.5 and 2.0 are retained as deliberately more extreme sensitivity
checks. A candidate secondary peak must have at least 5% prominence, be
separated from the main peak by at least 0.75 reference bandwidths, and have an
intervening valley no higher than 80% of the smaller peak. It is called stable
only if it persists across the reasonable bandwidths and appears in at least
three of the five individual chains. Joint-posterior plots and pooled and
per-chain summaries are reviewed alongside this marginal screen.

Across the 19 benchmark cases, no stable separated marginal mode or joint
posterior group is identified. Cases 2, 5, and 8 contain smoothing-sensitive
$\mu$ shoulders and therefore remain flagged rather than declared multimodal.
The mostly strong negative dependence supports an equifinality interpretation
and the row-wise calculation of mean transit time, but it does not prove that
every posterior is unimodal. Full bandwidth settings, correlations, chain
flags, and diagnostic figures remain in the publication archive.
