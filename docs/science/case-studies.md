# Scientific Scope of the Field Benchmarks

These pages summarize the assumptions needed to interpret the two field
benchmarks in the PyAges v1.0 manuscript. They are demonstrations of the
documented workflows, not universally applicable preprocessing recipes.

## Holten H4

The Holten benchmark reproduces the four-bin interpretation of seven
production wells sampled in April 2010. It uses four observables: $^3$H,
corrected tritiogenic $^3$He, $^{85}$Kr, and $^{39}$Ar.
The observations, four-bin comparison, and field interpretation come from
Visser et al. (2013),
[doi:10.1002/2013WR014012](https://doi.org/10.1002/2013WR014012).

Scientific conventions:

- site-specific time-dependent inputs are used for $^3$H and $^{85}$Kr;
- $^{39}$Ar uses normalized modern atmospheric abundance and radioactive
  decay;
- tritiogenic $^3$He is derived from $^3$H decay, not loaded as an independent
  recharge history;
- a two-year unsaturated-zone delay is applied to the $^3$H--$^3$He pair;
- published $^3$He values are already corrected for noble-gas, degassing, and
  radiogenic effects, so those corrections are not repeated;
- a 0.5 TU $^3$He uncertainty is imputed for well 59-05 because its source
  uncertainty is absent; this is a benchmark convention, not a new analytical
  estimate.

The age classes are 0--20, 20--40, 40--60, and `>60 yr`. The first three use
uniformly discretized ages. The open-ended class uses the prescribed published
old-water signature: $^3$H and tritiogenic $^3$He at 310 years, zero $^{85}$Kr,
and $^{39}$Ar equal to 0.45 fraction modern. Its fitted fraction therefore
means mixing with that end member; it is **not** a fraction of water having
exactly age 310 years.

Four fractions are obtained from three bounded stick-breaking latent variables
so that they remain non-negative and sum to one. This article-specific helper
is distinct from the generic finite-bin `shapefree_n_oldbin` LPM. The maintained
example layout is described in {doc}`../examples/holten/README`.

```{figure} ../figures/example_holten_four_bin_validation.png
:alt: Four aligned panels compare PyAges posterior age fractions with Visser et al. values for seven Holten wells and the 0 to 20, 20 to 40, 40 to 60, and over 60 year classes.
:width: 100%
:name: holten-four-bin-validation

Holten H4 comparison for seven wells. Blue points and horizontal bars are the
PyAges posterior medians and central 10--90% intervals; orange diamonds are
the Visser et al. (2013) fractions. Across the 28 fractions, the mean absolute
difference is 0.00545, the RMSE is 0.00705, and the maximum absolute
difference is 0.01799. Agreement qualifies this documented benchmark and its
conventions; it does not turn the prescribed `>60 yr` end member into an exact
310-year age class. Export provenance is recorded in
`docs/figures/example_figures_provenance.json`.
```

The manuscript discusses a sensitivity experiment using a
Dirichlet(1,1,1,1) prior. The fresh external campaign now includes its immutable
manifest, retained chains, diagnostics and Figure C1. All diagnostic groups pass
the registered split-Rhat and ESS thresholds. This evidence remains a distinct
robustness analysis and does not replace the canonical latent-logit-uniform
Holten campaign.

## Ploemeur

Ploemeur is a pumped fractured-rock observatory in Brittany. Its monitoring
setting, instrumentation, and data-access context are described by the
[H+ Ploemeur--Guidel observatory](https://hplus.ore.fr/en/ploemeur/). The
PyAges dataset transformations and redistribution notes remain separately
recorded in {doc}`../reference/data-provenance`.

The demonstration uses CFC-11, CFC-12, and CFC-113 records from wells F09 and
F11, with 20% relative observation uncertainty. It compares two inference
problems per well:

- calibration to every available observation in the monitoring record;
- an independent calibration using only the 2014--2015 sampling window.

Both use the same shifted-exponential LPM, tracer histories, likelihood, and
stationary-distribution assumption. Groundwater age is summarized for each
posterior sample by the distribution median
$t_{50}=\mathrm{shift}+\mu\ln(2)$.

At F09, the longer record resolves an ambiguity that remains in the isolated
window and favors a younger solution. At F11, the longer record yields a
concentrated posterior but persistent discrepancies among CFC-11, CFC-12, and
CFC-113. The latter is a model-adequacy warning: posterior concentration and
multi-chain convergence do not imply that all tracers are explained by the
adopted model.

The comparison measures the information supplied by different temporal
sampling extents under one stationary LPM. It does not infer a time-varying age
distribution and does not compare alternative LPM families for the site.

```{figure} ../figures/example_ploemeur_record_comparison.png
:alt: Six panels show CFC-11, CFC-12, and CFC-113 observations for Ploemeur wells F11 and F09 together with full-record and 2014 to 2015-only shifted-exponential calibration curves and uncertainty bands.
:width: 100%
:name: ploemeur-record-comparison

Ploemeur observations and fitted latent responses for F11 (top) and F09
(bottom). Black points carry the adopted 20% observation uncertainty; orange
rings mark the observations used by the independent 2014--2015-only fits.
Blue curves use each well's complete record and red curves use only that short
window; shaded bands are posterior intervals of the latent modeled response,
not posterior predictive intervals. At F09 the longer record resolves an
ambiguity left by the short window. At F11 neither convergence nor posterior
concentration removes persistent tracer-specific disagreement. Export
provenance is recorded in `docs/figures/example_figures_provenance.json`.
```

### Current F09 2010 executable qualification

The maintained multi-chain example is a separate, narrower qualification. It
uses only the three F09 observations from 2010, `exp_shifted`, a fallback equal
to 1% of the mean tracer-history response for every zero uncertainty
placeholder, and no informative parameter prior. Five chains pass the
registered folded rank-normalized R-hat and bulk/tail ESS gates; representative
retained rows are also recomputed through the forward operator.

Its concentration checks concern fitted latent predictions at the same
observations used in the likelihood. PyAges does not draw new observation
noise, so this is an in-sample latent-fit check, not posterior predictive or
out-of-sample validation. The field data do not provide known true `mu` or
`shift` values.

The exact command, protocol, observed diagnostics, cost, and limitations are
in {doc}`../examples/ploemeur-multichain`. This current test must not be
conflated with the manuscript's F09/F11 full-record versus window comparison
described above.

### Prior-active and temporal executable qualifications

Two additional PyAges 1.0.2 profiles broaden software and scientific coverage
without changing the interpretation of the historical benchmark:

- the F09 2010 `ig_shifted` profile uses the canonical three-parameter uniform
  prior conditioned on the calibration ranges for initialization. It replaces
  zero uncertainty placeholders with 20% of the mean tracer-history response.
  Its chains converge, but posterior `sigma` remains close to the 30-year upper
  support. This is retained as an explicit upper-support warning rather than
  presented as identification;
- the F09 temporal `exp_shifted` profile calibrates one stationary LPM against
  all 58 observations from 20 dates. It exercises the canonical temporal
  workflow and passes its registered convergence and in-sample residual gates.

Neither profile supplies field parameter truth or independent validation data.
The single-date profiles use different uncertainty scales and do not constitute
a controlled comparison between `exp_shifted` and `ig_shifted`.
The exact protocols and limits are in
{doc}`../examples/ploemeur-ig-shifted-prior-multichain` and
{doc}`../examples/ploemeur-temporal-multichain`.
