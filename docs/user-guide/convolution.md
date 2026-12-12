# Direct convolution

This page covers programmatic forward calculations with the supported
`pyages.convolution` API. The normative equations and numerical conventions
remain in {doc}`../scientific-methods`; this page focuses on using the API.

## One tracer and one date

```python
from pyages.convolution import Convolution
from pyages.lpm import build_lpm
from pyages.tracer import build_tracer

tracer = build_tracer("cfc11")
lpm = build_lpm("exp")
convolution = Convolution(tracer, date=2010.0)

concentration = convolution.convolve(lpm)
represented_mass = convolution.window_mass(lpm)
diagnostics = convolution.diagnostics
```

The observation date is a finite decimal year and cannot precede
`tracer.datemin`. Dates newer than `tracer.datemax` are allowed: a chronicle
tracer contributes zero recharge outside its declared range, while configured
production still follows the tracer response law.

The integration window is `[0, date - tracer.datemin]`. Probability mass older
than that window contributes zero and is not renormalized. Consequently,
`represented_mass < 1` can explain a reduced modeled concentration for a short
input history.

## Diagnostics and prepared grids

After a continuous or mixed convolution, `convolution.diagnostics` contains:

| Field | Meaning |
| --- | --- |
| `window_mass` | LPM probability mass represented by the tracer history |
| `n_bins` | Number of cached tracer-response bins used |
| `min_weight` | Smallest raw CDF bin difference before roundoff clipping |
| `clipped_weight_count` | Number of roundoff-sized negative weights clipped |

Pure Dirac and double-Dirac paths return `None` for `diagnostics` because they
do not use an integration grid. `window_mass(lpm)` remains available for every
strategy.

A generic binary mixture recursively evaluates each component with its own
strategy and returns their weighted concentration. Its diagnostic
`window_mass` is the same weighted combination. When at least one component
uses an integration grid, the remaining diagnostic fields summarize those
continuous calculations; a mixture containing only point masses returns
`None`, like the underlying point-mass paths.

`convolution.prepare()` eagerly constructs the tracer-only grid. Passing an LPM
as `convolution.prepare(lpm)` also prepares any representation-specific cache;
calibration workflows do this automatically. Repeated LPM evaluations at the
same observation date reuse the prepared state. The returned
`PreparedTracerGrid` and its NumPy arrays are read-only snapshots. Assigning a
new `convolution.date` invalidates all date-dependent caches and diagnostics.
When an explicitly supplied LPM is handled by the opt-in legacy backend, the
backend owns its prepared state and `prepare(lpm)` returns `None`; calling
`prepare()` without an LPM always returns the tracer grid.

For a piecewise-uniform shape-free model, PyAges integrates the tracer response
once for each fixed age bin. If `R_j` is that response and `f_j` is the current
stick-breaking fraction, every later proposal evaluates only

```{math}
C = \sum_j f_j R_j.
```

The cached basis is private, immutable, and specific to the tracer, observation
date, numerical grid, and age-bin geometry. A different date or geometry forces
recomputation. The ordinary CDF/partial-first-moment integrator remains the
reference path used by numerical equivalence tests; this optimization does not
change support truncation or renormalize old water.

## A date range

```python
frame = convolution.convolve_date_range(
    lpm,
    2000.0,
    2005.0,
    resolution=5,
)
```

`resolution` is the number of equal intervals, so this example returns six
rows including both endpoints. It must be an integer greater than or equal to
one. The method restores the original `convolution.date` before returning,
including when an evaluation raises an exception.

## Several tracers

```python
from pyages.convolution import ConvolutionTracers

tracers = ConvolutionTracers(
    names=["cfc11", "cfc12", "sf6"],
    date=[2010.0, 2010.0, 2012.0],
)

values = tracers.convolve(lpm, return_type="array")
table = tracers.convolve(lpm, return_type="dataframe")
observations = tracers.convolve(lpm, return_type="concentrations")
```

The `array` return type is a list ordered like `names`. Use `concentrations`
when units and sampling dates must remain attached to the values. An unknown
return type is rejected before numerical work begins.

## Coupled tritium and tritiogenic helium-3

Tritium is the radioactive parent; retained tritiogenic helium-3 is its stable
daughter. Both responses must use the same recharge history:

```python
from pyages.tracer import build_tracer, build_tritium_helium_tracers

tritium_input = build_tracer("3H")
tritium, helium3 = build_tritium_helium_tracers(tritium_input)

recharge_date = 1990.0
age = 12.32
remaining = tritium.get_concentration(recharge_date, age)
produced = helium3.get_concentration(recharge_date, age)
```

After one half-life, `remaining` and `produced` are each half the tritium input
for 1990. The helium result uses `TU_equivalent` and represents only helium-3
created by tritium decay and retained in a closed system. Atmospheric,
terrigenic or radiogenic helium and helium loss are not silently included.

The packaged tritium chronicle starts in 1957.5. Studies needing older recharge
must supply and justify a pre-chronicle tritium input instead of assuming that
the generic builder can reconstruct it.

## Historical TracerLPM compatibility

Historical TracerLPM archives used numerical conventions that differ from the
default continuous PyAges calculation. Select them explicitly; do not modify a
study-wide default silently:

```python
from pyages.convolution import Convolution, ConvolutionSettings
from pyages.tracer import build_tracer

tracer = build_tracer(
    "3H",
    sampling="left_cell",
    outside_oldest="extend_oldest",
)
settings = ConvolutionSettings(integration_backend="legacy_tracerlpm_dm")
compatibility = Convolution(tracer, date=2010.0, grid_settings=settings)
```

`left_cell` keeps the value at a history knot constant until the next knot.
`extend_oldest` continues the oldest value into the remote past and therefore
sets `window_mass` to one for supported non-negative-age models. The
`legacy_tracerlpm_dm` backend additionally reproduces the model-specific DM
grid, date flooring, midpoint response and stopping rule documented for
TracerLPM 1.1. It is a reproducibility backend, not a replacement for the
default continuous definition.

These three choices are recorded in tracer and calibration target signatures.
When a vadose-zone delay is involved, archive its physical value, its effective
value after any grid phasing, the rounding rule, and whether it was applied to
each tracer.

## Numerical controls

```python
from pyages.convolution import ConvolutionSettings

settings = ConvolutionSettings(
    absolute_tolerance_factor=2.5e-4,
    relative_tolerance=1.0e-2,
)
convolution = Convolution(tracer, date=2010.0, grid_settings=settings)
```

These controls cover both tracer-grid preparation and continuous integration;
they do not sample the LPM density and are not a formal total-error bound. Keep
the defaults unless a documented sensitivity study supports another choice.
Publication calculations using non-default settings should record every value
and archive a convergence comparison.

## Errors that stop a calculation

PyAges rejects non-finite dates, tracer responses, Dirac ages, CDF or moment
values; invalid mixture weights; non-monotonic or out-of-bounds CDFs; and
inconsistent partial first moments. These are model-contract failures rather
than missing-history truncation. A legitimate old tail is represented by a
finite `window_mass` below one, not by an exception.
