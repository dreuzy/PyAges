# Scientific and numerical conventions

This page is the implementation-level methods reference for PyAges. It states
the equations and conventions needed to reproduce a scientifically equivalent
calculation. User inputs are described in the {doc}`user guide
<user-guide/index>`; the longer qualification records are linked in
{doc}`reports/index`. It is the normative source for equations, numerical
defaults, boundary behavior, and output transformations. The thematic pages on
the {doc}`scientific overview <scientific-overview>` explain interpretation,
validation, field cases, and reproducibility without redefining those
implementation contracts.

## Forward model and units

For an observation at decimal year $t$, PyAges predicts tracer concentration

```{math}
:label: forward-convolution

C(t;\theta)=\int_{0}^{T_{max}}K(t,\tau)\,dF_\theta(\tau),
\qquad T_{max}=t-t_{min}.
```

$\tau$ is water age in years, $F_\theta$ is the LPM transit-time probability
measure, and $K(t,\tau)$ is the complete response supplied by the tracer at
recharge date $t-\tau$. $K$ includes configured radioactive decay or in-situ
production. $C$ and $K$ retain the concentration unit declared by the tracer,
whereas $F$ is dimensionless. Uncertainty-scaled and relative residual
objectives are dimensionless. An absolute L1 objective retains the
concentration unit and an absolute squared-L2 objective retains its square;
those absolute objectives are scientifically comparable across observations
only when their units and scales are commensurable.

Observation units are explicit and must match the corresponding tracer unit
exactly. This contract is checked once when the calibration or temporal-plot
boundary assembles observations and tracers. No unit lookup, conversion, or
comparison occurs in convolution, objective, optimization, or sampling loops.
Physical preprocessing conversions such as dissolved CFC `pmol/kg` to an
atmospheric-equivalent `pptv` scale are never implicit.

The integration window is the closed interval $[0,T_{max}]$. Mass older than
the available recharge record contributes zero and is **not renormalized**.
Consequently, a constant unit tracer returns the represented window mass, not
necessarily one. The value is available from
{py:meth}`pyages.convolution.convolution.Convolution.window_mass` and, after a
continuous or mixed convolution, from ``diagnostics.window_mass``. This
choice exposes rather than hides truncation of old LPM tails.

Continuous, point-mass, and mixed probability measures use separate paths:

- continuous LPMs use the CDF/partial-moment method below;
- a Dirac mass at age $\tau_0$ contributes $K(t,\tau_0)$ when
  $0\leq\tau_0\leq T_{max}$ and zero otherwise;
- two-Dirac models sum both weighted contributions;
- mixed models evaluate the point mass directly and the normalized continuous
  component separately, then apply each mixture weight exactly once.
- piecewise-uniform models precompute the response of each fixed age bin and
  combine those responses with the current normalized bin masses.

The implementation entry point is
{py:class}`pyages.convolution.convolution.Convolution`. The derivation,
performance evidence, and migration from PDF/Simpson integration are recorded
in {doc}`convolution-method-evolution-report`.

## Continuous convolution

The cached age grid resolves variation in $K$, not narrow features in the LPM
PDF. At every bin $[a_i,b_i]$, the LPM supplies

```{math}
F(t)=P(T\leq t),\qquad
M(t)=E[T\,1(T\leq t)].
```

PyAges computes the exact probability mass and centered first moment

```{math}
w_i=F(b_i)-F(a_i),\qquad
q_i=M(b_i)-M(a_i)-a_iw_i.
```

For the affine tracer representation
$K(\tau)=K(a_i)+s_i(\tau-a_i)$, its contribution is

```{math}
C_i=K(a_i)w_i+s_iq_i.
```

This expression is exact for affine $K$ regardless of the width or position of
the LPM density. When the sampled midpoint curvature is too large for the
affine assumption, the code uses $K((a_i+b_i)/2)w_i$ in that bin. CDF values
outside $[0,1]$, CDF non-monotonicity, and inconsistent partial moments raise
a ``ConvolutionError``; only probability-bound or negative-weight deviations
compatible with floating-point roundoff are clipped.

### Piecewise-uniform response basis

For fixed age bins $B_j=[u_j,v_j]$ with current normalized masses $f_j$, let
$U_j$ be the unit-mass uniform distribution on $B_j$. Linearity gives

```{math}
C(t;f)=\sum_j f_j R_j(t),\qquad
R_j(t)=\int_0^{T_{max}}K(t,\tau)\,dU_j(\tau).
```

For `shapefree_n_oldbin`, PyAges evaluates each $R_j$ once with the same
prepared tracer grid and CDF/partial-moment kernel as ordinary continuous
convolution. Later parameter proposals reconstruct the fractions through stick
breaking and require only the displayed linear combination. The cache is an
immutable derivative of the tracer, observation date, grid settings, and fixed
bin edges. A date or geometry change invalidates it. Finite-window mass and
diagnostics are reconstructed from the cached component CDFs, so old mass is
still omitted without renormalization.

The previous direct continuous calculation remains an equivalence oracle in
tests over boundary and seeded random fraction states. The optimization changes
floating-point operation order but not the numerical method or scientific
support convention.

### Adaptive-grid controls

{py:class}`pyages.convolution.settings.ConvolutionSettings` accepts a bin when

```{math}
\max(K_a,K_m,K_b)-\min(K_a,K_m,K_b)
\leq f_a\max(K_g,\epsilon)+f_rK_{local}.
```

| Setting | Default | Meaning and numerical implication |
| --- | ---: | --- |
| ``absolute_tolerance_factor`` | $5\times10^{-4}$ | Global tracer-response scale $f_a$ |
| ``relative_tolerance`` | $2\times10^{-2}$ | Local response scale $f_r$ |
| ``linear_curvature_factor`` | $0.1$ | Fraction of that tolerance allowed for affine midpoint curvature |
| ``max_subdivisions`` | 20 | Maximum bisections of an initial interval; failure is explicit |
| ``max_bins`` | 20,000 | Hard memory/run-time bound; failure is explicit |
| ``floating_weight_epsilon_factor`` | 64 | Machine-epsilon multiplier for roundoff clipping only |

### Forward qualification contract

The independent 270-case benchmark applies a separate acceptance contract; it
does not reuse the adaptive-grid settings themselves as accuracy claims. For an
input-history scale $C_s=\max_t|C_\mathrm{input}(t)|$, results at or above
$10^{-3}C_s$ must have an absolute symmetric relative difference no greater
than $5\times10^{-4}$ (0.05%). Below that boundary, the absolute difference
must not exceed $2\times10^{-5}C_s$. Results must also be finite and remain
within physical bounds. Every case must pass at the default grid and at all
configured tighter grids. The versioned values are in
``validation/tracerlpm/benchmark/configs/campaign.yaml`` and the evidence is in
{doc}`reports/forward_qualification_2026-08-27`.

These values are dimensionless numerical controls, not fitted or physical
parameters, and they do not constitute a formal global error bound. A
publication using non-default values should archive them and demonstrate that
scientific conclusions are insensitive to further refinement. Chronicle knots
seed the grid, and a one-sided value is preserved at the newest-data boundary
because the tracer response is zero outside its declared record.

## Inverse-Gaussian convention

The ``ig`` model uses physical mean transit time $M=\mathtt{mu}$ and standard
deviation $S=\mathtt{sigma}$, both in years:

```{math}
g(x)=\sqrt{\frac{\lambda}{2\pi x^3}}
\exp\left[-\frac{\lambda(x-M)^2}{2M^2x}\right],
\quad x>0,\qquad \lambda=\frac{M^3}{S^2}.
```

SciPy receives dimensionless ``shape = (S/M)^2`` and
``scale = M^3/S^2``. SciPy's argument named ``mu`` is therefore not PyAges's
physical ``mu``. For ``ig_shifted``, $T=t_0+X$: support begins at ``shift``,
the complete mean is ``shift + mu``, and its standard deviation is ``sigma``.
The raw partial moment used in convolution is

```{math}
E[T1(T\leq t)]
=t_0F_X(t-t_0)+E[X1(X\leq t-t_0)].
```

The CDF's reflected normal term is evaluated in log space to avoid overflow
for narrow distributions. The historical coordinate migration and result
impact are in {doc}`scientific-migration-ig-decay`. The density convention
follows Waugh and Hall (2002),
[doi:10.1029/2000RG000101](https://doi.org/10.1029/2000RG000101). This is a
mathematical age-spectrum reference from atmospheric transport, not a
groundwater field validation; see {doc}`reference/scientific-literature`.

## Objective and likelihood conventions

For ordered observations $y_i$, model values $m_i(\theta)$, and reported
one-standard-deviation errors $\sigma_i>0$ in matching units, the calibration
objective is

```{math}
\chi^2(\theta)=\sum_{i=1}^{n}
\left(\frac{m_i(\theta)-y_i}{\sigma_i}\right)^2.
```

The default `GaussianIndependent` likelihood assumes independent, unbiased
Gaussian errors with known standard deviations. Its normalized log likelihood
includes $-\log(\sigma_i\sqrt{2\pi})$ for every observation and exposes those
observation-level contributions. Its posterior-target contribution omits only
these parameter-independent constants and is therefore exactly
$-\chi^2/2$, preserving the historical numerical target. PyAges does not
currently provide another likelihood family or represent an observation-error
covariance matrix. Mathematical domains, calibration ranges, and priors are
separate from $\chi^2$.

Three objective quantities must not be interchanged:

| Context | Stored name | Quantity |
| --- | --- | --- |
| optimization and MH target internally | not exported directly | $\chi^2$ |
| ``LpmSampleTable`` result tables | ``obj_function`` | Historical compatibility name for $\sqrt{\chi^2/n}$, dimensionless; no degrees-of-freedom correction. It is a fit diagnostic, not the MH log target and not a configurable deterministic objective value. |
| Deterministic inversion result | ``objective_value`` | Exact scalar selected by `ObjectiveSpec`: an L1 sum or squared-L2 sum on the declared absolute, relative, or uncertainty scale |
| Deterministic inversion result and manifest | ``chi_square`` | $\sum_i[(m_i-y_i)/\sigma_i]^2$, reported independently of the selected deterministic objective |
| Deterministic inversion result and manifest | ``normalized_residual_rms`` | $\sqrt{\chi^2/n}$; the explicit name for the value historically stored as `obj_function` |
| systematic parameter maps | ``half_log_chi_square`` | $\tfrac12\log(\max(\chi^2,\mathrm{tiny}))$ |

The function ``normalized_residual_norm`` computes $\sqrt{\chi^2/n}$ after
normalization by uncertainty; it is not an RMSE in concentration units.

### Deterministic L1/L2 inversion

The public deterministic inversion API keeps the forward prediction
$m_i(\theta)$ fixed and varies only residual scoring. Its three residual scales
are

```{math}
r_i^{(\mathrm{absolute})}=m_i-y_i,\qquad
r_i^{(\mathrm{relative})}=
\frac{m_i-y_i}{\max(|y_i|,\epsilon)},\qquad
r_i^{(\mathrm{uncertainty})}=\frac{m_i-y_i}{\sigma_i},
```

with a finite positive relative floor $\epsilon$. Its default is $10^{-12}$ in
the observation concentration units and should be configured when a tracer's
detection limit requires another meaningful zero-observation scale. For any
selected scale $s$, the two supported losses are

```{math}
J_{L1}^{(s)}(\theta)=\sum_i|r_i^{(s)}(\theta)|,
\qquad
J_{L2}^{(s)}(\theta)=\sum_i(r_i^{(s)}(\theta))^2.
```

The L2 value is the sum of squares, not its square root. Consequently,
uncertainty-scaled L2 is exactly $\chi^2$, while relative L1 and relative L2
give a controlled comparison with the same prepared observations, tracer
histories, LPM, convolution, calibration ranges, initial points, and optimizer.
Absolute L1/L2 aggregation is not dimensionless and is scientifically valid
only when the participating concentrations have commensurable units and
scales.

Every deterministic result additionally evaluates common diagnostics at the
selected optimum: relative L1, relative mean absolute residual, relative
squared L2, relative RMS, maximum absolute relative residual, standardized L1,
mean absolute standardized residual, $\chi^2$, normalized-residual RMS, and
maximum absolute standardized residual. These diagnostics describe one fitted
state; they do not retroactively change the criterion that selected it. A
target fingerprint and the full set of named optimizer starts and outcomes are
retained so paired L1/L2 runs can be audited and serialized.

This deterministic choice is not a likelihood switch. `ObjectiveSpec` has no
implicit conversion to `LikelihoodSpec`. Simplex/FUQ keep their existing
uncertainty-weighted squared-L2 definitions, and the explicit MH likelihood
below remains Gaussian unless a contributor supplies a likelihood explicitly.

## Metropolis-Hastings target and sampling

Within the configured LPM calibration range, the enabled target is

```{math}
\log\pi(\theta)=-\frac12\chi^2(\theta)+\log p(\theta)+c.
```

Disabled likelihood or prior terms are omitted. States outside the calibration
range or configured prior support have log density $-\infty$. The calibration
range is validated as a subset of the LPM formula's mathematical domain.
Prior densities are evaluated directly in log space after an exact zero check;
no positive probability floor is substituted for zero support. Given proposal
density $q$, acceptance uses

```{math}
\log u < \log\pi(\theta')-\log\pi(\theta)
+\log q(\theta\mid\theta')-\log q(\theta'\mid\theta),
\quad u\sim U(0,1).
```

Physical-coordinate and linear sum/difference fixed Gaussian proposals are symmetric. The
``scipy_ig_correlated`` proposal is symmetric in SciPy shape/scale/shift
coordinates but not in physical $(M,S,t_0)$ coordinates. Since
$|\partial(shape,scale)/\partial(M,S)|=2/S$, its Hastings correction is
$\log(S_{proposed}/S_{current})$.

The opt-in ``bounded_logit`` coordinates map each finite calibration interval
$(a_j,b_j)$ to the real line,

```{math}
z_j=\log\frac{\theta_j-a_j}{b_j-\theta_j}.
```

Production evaluates the same physical target $\pi(\theta)$. A Gaussian random
walk symmetric in $z$ therefore adds the exact correction

```{math}
\log\left|\frac{\partial z}{\partial\theta}(\theta)\right|
-\log\left|\frac{\partial z}{\partial\theta}(\theta')\right|.
```

Exact-boundary starts are rejected because they have no finite logit
coordinate. A finite transformed proposal that lies beyond the open interval
representable by a physical floating-point value is rejected as an ordinary MH
transition; it is never clipped onto a bound. Such rejections are counted in
the chain metadata. The optional ``multiple_step_sizes`` strategy first
selects a fixed, state-independent multiplier $f_k$, then proposes with covariance
$f_k^2s^2\widehat\Sigma$. Because every Gaussian component is symmetric in the
same coordinates, the mixture uses the same zero or Jacobian Hastings
correction. Component attempts and acceptances are recorded separately.

Multi-chain prior initialization is defined through bounded marginal
operations owned by `Prior`. Normal quantiles use the exact truncated-normal
law on the calibration interval. Uniform quantiles use the intersection of
the prior support and calibration range. Empirical quantiles invert trapezoidal
mass of the clipped piecewise-linear density. Positive-support tests use the
same definitions. One-chain `Prior.param_init` selects the configured
parametric center or a direct draw, then clips it to the calibration range.
Multi-chain execution permits only dispersed prior samples, stratified starts,
or explicit per-chain starts; none of these rules changes the posterior target.

``nsteps`` counts accepted and rejected transitions. With zero-based iteration
``i``, PyAges retains the current state when
``i > burn_in * nsteps`` and ``i % thinning == 0``. Rejected proposals therefore
appear as repeated states, as required for an unbiased chain sample. The seed
initializes NumPy ``default_rng``. A configuration retaining no state is
rejected before chain allocation, and the derived row count is recorded with
the sampler configuration. Burn-in, thinning, and an acceptance fraction are
not convergence diagnostics: publication runs should report multiple-chain
$\hat R$, effective sample size, and Monte Carlo uncertainty. Proposal
qualification evidence is in {doc}`reports/mh_proposal_qualification` and the
operational checklist is in {doc}`user-guide/calibration`.

Managed runs count every posterior-target evaluation separately for proposal tuning and
production chains. Transformed coordinates that cannot be represented as an
interior physical float are rejected before target evaluation, so the recorded
count—not merely `nsteps`—is the denominator for evaluation-efficiency
comparisons.

The implementation mirrors these mathematical boundaries.
`GaussianIndependent` implements `LikelihoodSpec` and evaluates both the
normalized total log likelihood and its per-observation terms.
`PosteriorTarget` applies calibration-range support and composes that likelihood
with the existing prior on a private LPM copy. It has no dependency on MH.
The sampler consumes this target directly and converts each
`PosteriorEvaluation` into its private
``(log target, chi-square, modeled concentrations)`` transition state. There
is no second MH-specific target class.
`MHConfig.likelihood` remains the backward-compatible enable/disable switch;
the default enabled spec remains `GaussianIndependent`. Sampler parameter
output records `likelihood_name` and JSON `likelihood_provenance`, including
the mean/error parameterization and target-normalization convention.

### Multi-chain proposal-tuning covariance and random streams

Let $x_{ct}$ be retained tuning draw $t$ from chain $c$, let $n_c$ be that
chain's retained count, and let $\bar x_c$ be its own mean. The common
production proposal starts from the pooled within-chain covariance

```{math}
\widehat\Sigma_w =
\frac{\sum_c\sum_{t=1}^{n_c}
(x_{ct}-\bar x_c)(x_{ct}-\bar x_c)^\mathsf{T}}
{\sum_c(n_c-1)}.
```

Here $x=\theta$ for ``physical`` and $x=z(\theta)$ for ``bounded_logit``. The
separate centering is normative: between-chain differences in tuning-chain
location are not proposal variance. For dimension $d$, define

```{math}
\bar v=\max\left(\frac{\mathrm{tr}(\widehat\Sigma_w)}{d},10^{-12}\right),
\qquad
\widehat\Sigma=\widehat\Sigma_w+r\bar v I,
```

where $r$ is `relative_ridge`. If needed, the implementation adds the smallest
machine-scale correction that makes $\widehat\Sigma$ positive definite even
when $r=0$. With automatic scaling and a Cholesky factor
$LL^\mathsf{T}=\widehat\Sigma$, each fixed production proposal is

```{math}
\theta'=\theta+\frac{2.38}{\sqrt d}Lz,
\qquad z\sim\mathcal N(0,I).
```

Proposal-tuning samples do not enter the posterior. The covariance, coordinate system,
global multiplier, and optional scale-mixture factors and weights are frozen
before production and are unrelated to the prior covariance. One `seed` feeds
three child `SeedSequence` branches for initialization, proposal tuning, and production,
then one child per chain. All realized seeds and starts are serialized. A null
master seed is generated once and must be recovered from provenance to replay
the run.

The exact folded rank-normalized split-R-hat, bulk/tail ESS, MCSE, constant
quantity, and qualification conventions are defined in
{doc}`science/inference`. The maintained executable evidence is summarized in
{doc}`reports/multichain-mh-qualification-2026-08-31`.

## Traceability matrix

| Scientific claim | Code contract | User/manual entry | Qualification evidence |
| --- | --- | --- | --- |
| finite-window convolution and mass | ``pyages/convolution/convolution.py`` and ``continuous_integration.py`` | this page; {doc}`user-guide/convolution` | ``tests/convolution/test_convolution_scientific.py``; {doc}`convolution-method-evolution-report` |
| adaptive tracer-grid semantics | ``pyages/convolution/tracer_grid.py`` and ``settings.py`` | this page | ``tests/convolution/test_convolution_settings.py`` |
| independent forward acceptance | ``validation/tracerlpm/benchmark/scripts/compare_pyages.py`` | this page | ``validation/tracerlpm/benchmark/tests/test_compare_pyages.py``; {doc}`reports/forward_qualification_2026-08-27` |
| IG physical moments and shift | ``pyages/lpm/models/inverse_gaussian*.py`` | this page; {doc}`user-guide/adding-lpm` | ``tests/lpm/test_inverse_gaussian_analytics.py``; {doc}`scientific-migration-ig-decay` |
| deterministic L1/L2 objectives and common comparison metrics | ``pyages/calibration/inversion.py``, ``problem.py``, and ``objective.py`` | {doc}`user-guide/calibration`; this page | ``tests/calibration/test_inversion.py``, ``test_objective_metrics.py``, and ``test_calibration_problem.py`` |
| MH target, priors, proposals, and retention | ``pyages/calibration/methods/mh/sampler.py``, ``prior.py``, ``proposals.py``, and ``config.py`` | {doc}`user-guide/configuration`; this page | ``tests/calibration/test_calibration_scientific_contracts.py`` and ``test_mh_proposals.py``; {doc}`reports/mh_proposal_qualification` |
| one-to-many-chain initialization, proposal-tuning covariance, diagnostics, and pooling gate | ``pyages/calibration/methods/mh/initialization.py``, ``pilot.py``, ``diagnostics.py``, ``runner.py``, and ``pyages/data_io/mh_results.py`` | {doc}`user-guide/multichain-mh`; this page | ``tests/calibration/test_mh_*.py`` and the four extensive example tests; {doc}`reports/multichain-mh-qualification-2026-08-31` |

For every published result, archive the PyAges release or commit, configuration,
input checksums, random seeds, dependency versions, numerical settings, and raw
chains or deterministic outputs. The article wrappers under ``article/`` and
workflow ``result_manifest.json`` files record these links for the current
manuscript calculations.
