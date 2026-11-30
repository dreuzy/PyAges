# Synthetic binary-mixture recovery

The maintained source example under
`examples/synthetic/mixture_recovery_single_date/` demonstrates a complete
calibration of the generic binary `mixture` LPM against known synthetic truth.
It uses an exponential first component, an inverse-Gaussian second component,
and four tracers observed in 2010.

Run it from a source checkout:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

The observations were generated with

```yaml
weight: 0.35
first__mu: 18.0
second__mu: 24.0
second__sigma: 6.0
```

The calibration treats the three component-shape parameters as known scenario
values:

```yaml
calibration:
  fixed_parameters:
    first__mu: 18.0
    second__mu: 24.0
    second__sigma: 6.0
```

Only `weight` remains free. Deterministic inversion therefore recovers
`weight=0.35` to optimizer precision. This is a deliberately identifiable
teaching problem, not evidence that four free mixture coordinates can always
be inferred from four tracer observations.

The example-local `data_lpm/mixture/params.yaml` is complete and copyable. To
select other registered components, change `mixture.components` and replace
the `first__...` and `second__...` declarations with all native parameters of
those components. Nested mixtures are not supported.

See {doc}`../user-guide/configuration` for every YAML field,
{doc}`../user-guide/calibration` for calibration choices and fixed parameters,
and {doc}`../science/lpm-reference` for the mixture equations and
identifiability limitations.
