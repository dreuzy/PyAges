# Scientific Validation Strategy

PyAges separates numerical correctness, inverse-solver behavior, and field-case
interpretation. A golden test alone only detects change; it cannot establish
that a scientific calculation is correct.

## Qualification layers

1. **Analytical invariants** verify distribution normalization, moments,
   decay, production, Dirac mixtures, and known convolution identities.
2. **Independent forward calculations** compare the production convolution
   with high-accuracy quadrature and independently prepared references.
3. **Cross-software inverse cases** compare mapped LPM parameterizations on
   identical synthetic tracer data.
4. **Posterior diagnostics** verify sampling convergence and expose parameter
   correlations and effective information.
5. **Field benchmarks** test the complete preparation, forward, inference, and
   reporting workflow against published or internally consistent cases.

## Executable traceability

The table maps each scientific claim category to executable evidence. Exact
module counts and short purposes are generated in {doc}`../dev/test-inventory`;
commands and selection rules are maintained in {doc}`../dev/testing`.

| Qualification layer | Executable evidence | CI scope | Supporting reference | Boundary of the evidence |
|---|---|---|---|---|
| Analytical invariants | `tests/lpm/`, `tests/tracer/`, and analytical modules in `tests/convolution/` | Standard suite on Python 3.12--3.14 | {doc}`lpm-reference` and {doc}`forward-model` | Covers declared models and sampled parameter regimes, not every possible extension |
| Independent forward calculations | `tests/convolution/test_convolution_scientific.py`, `tests/ploemeur/test_ploemeur_convolution_reference.py`, and TracerLPM reference tests | Standard suite plus `TracerLPM validation` | Independent quadrature and prepared reference fixtures | Agreement depends on documented grids and tolerances; shared inputs are not fully independent evidence |
| Cross-software inverse cases | `validation/tracerlpm/benchmark/tests/` plus the Excel-free batch, error, manifest, and tolerance tests in `validation/tracerlpm/tests/`, with the adapter compilation checked separately | `TracerLPM validation` and `.NET build` | Benchmark fixtures and mapped synthetic cases | GitHub CI does not execute Excel, the XLL, or native Solver on a qualified Windows host; a completed runner case remains explicitly unqualified when numerical references or configured tolerances are absent |
| Posterior diagnostics | Calibration proposal, prior, support, and scientific-contract modules plus the extensive synthetic, single-date, prior-active, and temporal multi-chain qualifications | Standard suite; selected extensive tests and reproduction campaigns | {doc}`inference`, {doc}`../user-guide/multichain-mh`, and {doc}`reproducibility` | Convergence diagnostics do not prove uniqueness, tracer consistency, or model adequacy |
| Field benchmarks | Golden and workflow modules in `tests/examples/` and `tests/ploemeur/`, including the three Ploemeur multi-chain qualifications | Standard and scheduled extensive suites | {doc}`case-studies`, {doc}`../examples/ploemeur-multichain`, {doc}`../examples/ploemeur-ig-shifted-prior-multichain`, {doc}`../examples/ploemeur-temporal-multichain`, versioned case inputs, manifests, and accepted fixtures | Results qualify the documented cases only and do not generalize automatically to another aquifer |
| Exploratory field characterization | `tests/examples/test_albuquerque_shapefree_multichain_scientific.py` | Scheduled extensive suite | {doc}`../examples/albuquerque`, versioned SSW 2007 inputs and result manifest | Checks a declared computational hypothesis; provisional uncertainties/support and absent independent reference prevent field qualification |

Software delivery checks add a separate layer: CLI, configuration, package,
Conda, documentation, and workflow tests verify that the qualified scientific
code can be installed and invoked. They are documented in {doc}`../dev/ci`
and should not be presented as additional scientific validation results.

## Results reported in the PyAges 1.1 manuscript revision

| Qualification | Scope | Result |
|---|---|---|
| Forward operator | 270 independent cases across PFM, EMM, EPM, and DM | All cases pass the two-regime contract; the largest symmetric difference is $2.15\times10^{-4}$ and the largest scaled absolute difference among near-zero cases is $1.09\times10^{-5}$ |
| Narrow and non-smooth LPM regimes | A shifted-exponential shift sweep plus 41 parameter sets from all 12 continuous built-in families | CDF--partial-first-moment integration remains regular without resolving a narrow density on a fixed grid; the largest gains occur for moving limits or integrable endpoint singularities, not for narrowness alone |
| PyAges--TracerLPM inverse comparison | 480 paired EPM and DM cases; relative L1 and L2 sensitivity | Relative L2 reduces mean-age error in 288 cases versus 187 for L1; second-parameter recovery is inconclusive and remains sensitive to bounds and local minimization |
| Shifted-exponential identifiability | 19 exact synthetic four-tracer cases with an 8% likelihood error | All pass split-$\hat R<1.01$; minimum pooled ESS 756; no stable separated posterior group is found by the exploratory smoothing- and chain-sensitivity screen |
| Holten H4 | Seven wells, four observables, four age fractions | All 28 posterior-median fractions within 0.02 of the published values; mean absolute difference 0.0055 |
| Field robustness | Holten prior sensitivity and Ploemeur 10--30% observation-error sensitivity | Holten changes by at most 0.021 in any median fraction; the Ploemeur full-record/window ordering persists, while the absolute F09 estimate remains error-scale sensitive and the F11 mismatch persists |

The numerical designs, posterior-shape protocol, and field sensitivities are
expanded in {doc}`reproducibility`, {doc}`inference`, and
{doc}`case-studies`. The version-specific software comparison is maintained in
{doc}`../reference/related-software`.

### Historical 133-case baseline

For the earlier 133-case campaign, relative discrepancy means
$|C_\mathrm{PyAges}-C_\mathrm{reference}|/|C_\mathrm{reference}|$ when the
reference is non-zero and `NaN` otherwise. The historical calculation did not
use a $10^{-14}$ denominator floor. Checksum-protected reports and manifests
remain unchanged. In that campaign, 95% of comparisons were below
$3.6\times10^{-5}$ and the maximum was $1.4\times10^{-4}$ at the default
tolerances. These values document the earlier baseline; the 270-case contract
is the qualification reported in the current revision.

A 270-case forward matrix uses an explicit two-regime rule to avoid
unstable relative errors near zero. All 270 cases pass at the default grid and
at the 0.5× and 0.25× tighter grids; deliberately looser 2× and 4× grids fail
12 and 24 cases respectively. The rule and the non-archived implementation run
are documented in {doc}`../reports/forward_qualification_2026-08-27`.

The cross-software exercise is a qualification, not a ranking of optimizers.
PyAges uses an uncertainty-weighted squared-residual objective, whereas the
native TracerLPM workflow uses an absolute-relative-residual objective through
Excel Solver. Differences on noisy realizations can therefore reflect the
objective as well as discretization and optimization.

## Qualification decisions and remaining gaps

The refreshed Ploemeur F09 extensive golden is reproducible on Ubuntu and on
the qualified Windows/Python 3.12 environment. The review in
{doc}`../reports/ploemeur_f09_golden_qualification_2026-08-29` found exact
agreement with the committed values and confirmed finite, bounded outputs, but
also found that the deliberately short 200-transition chains have insufficient
acceptance and state diversity for posterior interpretation. The fixture is
therefore qualified as a deterministic software-regression baseline only; it
is not an independently converged scientific posterior reference.

Four separate opt-in tests add scientific evidence for the multi-chain
examples included in PyAges 1.0.2:

- `test_synthetic_recovery_multichain_scientific.py` runs four dispersed
  chains, requires the article R-hat/ESS gates, and checks marginal and joint
  recovery of the versioned `mu=28`, `shift=4` truth together with the four
  fitted latent tracer predictions;
- `test_ploemeur_multichain_scientific.py` runs five dispersed chains on the
  historical F09 2010 three-observation example, requires the same convergence
  gates, checks support and joint-row integrity, independently recomputes
  representative forward predictions, and evaluates in-sample standardized
  residuals of fitted latent concentrations;
- `test_ploemeur_ig_shifted_prior_multichain_scientific.py` exercises the
  active parametric prior, three-parameter shifted inverse Gaussian geometry,
  and records contact with the upper `sigma` support rather than
  interpreting convergence as identifiability;
- `test_ploemeur_temporal_multichain_scientific.py` runs the canonical temporal
  workflow over 58 observations and 20 dates, checking convergence, prior and
  proposal provenance, joint-row integrity, independent forward evaluations,
  and in-sample residual limits.

An additional Albuquerque shape-free test executes five chains and verifies
fraction normalization, joint-row integrity, fresh forward recomputation,
diagnostics, and provenance. It is categorized separately as exploratory: the
three observations do not identify four latent coordinates by themselves, and
its provisional 1% error fallback and 120-year old-bin support still need
scientific validation. It therefore does not enlarge the four-case release
qualification archive.

The synthetic result qualifies this one fixed noisy realization; it is not a
frequentist coverage experiment over repeated noise draws. Ploemeur has no
known field parameter truth, so its tests establish reproducible convergence
and internal coherence of fitted latent predictions in-sample, not uniqueness
of an LPM or independent hydrogeological validation. None of these tests draws
new observation noise, so their concentration intervals are not posterior
predictive distributions. Exact protocols, descriptive diagnostics, commands,
and costs are recorded in
{doc}`../reports/multichain-mh-qualification-2026-08-31`.

The single-date shifted-exponential and inverse-Gaussian profiles replace zero
uncertainty placeholders with 1% and 20% of the tracer-history mean,
respectively. The temporal profile instead uses 20% of the absolute observed
concentration. These policies are case assumptions rather than validated
laboratory errors, and the two single-date profiles are not a controlled
cross-LPM comparison.

The scheduled and manually dispatched extensive CI job places pytest temporary
outputs under `.artifacts/extensive-pytest` and uploads all multi-chain result
trees even if the job fails. GitHub retains the raw chain, diagnostic, proposal,
and provenance files for 30 days. This makes a run reviewable, but the expiry
means that a publication must still deposit a durable, checksum-addressed copy
with the exact inputs, environment, source commit, and run metadata.

The TracerLPM/Excel case remains only partially portable, and the external
Holten Dirichlet-sensitivity campaign remains locally unvalidated until its
chains, diagnostics, environment, seeds, and checksums are imported and
reviewed. Current case status is recorded in {doc}`reproducibility`.

The remaining external gaps do not invalidate the analytical tests or the
separately qualified cases above. They do prevent the affected external
baselines from being described as fully independently validated.

## What these results do not establish

- They do not validate every possible tracer, LPM, prior, or field site.
- They do not remove structural uncertainty from choosing an LPM family.
- They do not show that posterior precision implies tracer consistency or
  hydrogeological realism.
- They do not make a stationary LPM suitable for genuinely time-varying
  transit-time distributions.

Detailed protocols and historical decisions remain in
{doc}`../reports/index`. Reproduction entry points and manifest rules are
documented in {doc}`reproducibility`. The test traceability matrix is maintained
in {doc}`../dev/testing`.
