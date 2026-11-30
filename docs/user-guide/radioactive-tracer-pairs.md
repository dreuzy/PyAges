# Radioactive Tracers and Parent--Stable-Daughter Pairs

This guide shows how to use the built-in ideal old-groundwater tracers and the
coupled tritium/tritiogenic-helium response.  It also states what these compact
models do **not** represent, so a convenient calculation is not mistaken for a
complete field interpretation.

## Three times that must not be confused

For a sample collected in 2010 containing water that travelled for 20 years:

| Quantity | Value | Meaning |
| --- | ---: | --- |
| sampling date | 2010 | date on which the water was sampled |
| water age | 20 yr | elapsed underground travel time |
| recharge date | 1990 | date on which the water entered the modeled system |

Every tracer call therefore uses:

```python
tracer.get_concentration(date=1990.0, time=20.0)
```

The first argument is never the sampling date.  During convolution PyAges
calculates the recharge date as `sampling date - water age` for every age
represented by the LPM.

## Coupled tritium and tritiogenic helium-3

Let `C0(r)` be the tritium concentration at recharge date `r`, `t` the water
age, and `lambda = ln(2) / T_half` the decay rate.  In a closed system where
every decayed tritium atom produces one retained, stable tritiogenic-helium
atom, PyAges calculates:

```text
remaining 3H       = C0(r) exp(-lambda t)
produced 3He_trit  = C0(r) [1 - exp(-lambda t)]
```

Consequently:

```text
remaining 3H + produced 3He_trit = initial 3H
```

The two responses must share one recharge history.  Construct them together:

```python
from pyages.tracer import build_tracer, build_tritium_helium_tracers

tritium_input = build_tracer("3H")
tritium, helium = build_tritium_helium_tracers(tritium_input)
```

The builder reads the half-life already checked in the data-backed `3H`
definition.  It does not copy `12.32` years into a second Python default.  For
a formula-based input without decay metadata, supply the half-life explicitly:

```python
tritium, helium = build_tritium_helium_tracers(
    formula_based_input,
    half_life=12.32,
)
```

If a data-backed source and the explicit argument state different half-lives,
construction stops with an error.

### Convolution and calibration

Objects that were constructed together cannot be recovered faithfully by
loading two unrelated catalogue names.  Pass the actual objects to the batch
convolution:

```python
from pyages.convolution import ConvolutionTracers
from pyages.lpm import build_lpm

lpm = build_lpm("exp")
coupled = ConvolutionTracers.from_tracers(
    [tritium, helium],
    date=2010.0,
)
modeled = coupled.convolve(lpm)
```

The same objects can be used in calibration.  Observation rows must have the
same names, order, dates, and units:

```python
from pyages.calibration import CalibrationProblem

problem = CalibrationProblem(
    observations,
    "exp",
    tracer_objects=[tritium, helium],
).prepare()
```

This coupled-object route is currently a Python interface. The ordinary YAML
and command-line workflows resolve each observation name independently from the
tracer catalogue, so they cannot yet declare that two rows share one constructed
parent--daughter object. Use the Python calls above for coupled calibration; do
not put unrelated catalogue entries named `3H` and `3He_trit` in a workflow and
assume that they share an input.

The calibration identity records the common input fingerprint, half-life,
component (`parent` or `daughter`), name, unit, and date range.  A completely
arbitrary formula can still be convoluted, but traceable calibration requires
that its input expose a reproducible scientific signature.

### Interpretation limits

`3He_trit` is expressed in `TU_equivalent`: the amount of tritium that decayed,
not a general dissolved-helium concentration.  The compact model excludes:

- atmospheric, terrigenic, and radiogenic helium;
- loss or exchange of helium after recharge;
- daughter decay or a branching yield different from one;
- site-specific unsaturated-zone corrections unless the supplied recharge
  history already includes them.

## Ideal krypton-81

The built-in `81Kr` tracer starts from `1 fraction_modern` and applies a
229,000-year half-life.  It represents constant modern atmospheric krypton at
recharge followed only by radioactive decay in a closed water parcel:

```python
from pyages.tracer import build_tracer

krypton81 = build_tracer("81Kr")
remaining = krypton81.get_concentration(date=-100_000.0, time=229_000.0)
# remaining is 0.5 fraction_modern
```

An observation reported as percent modern krypton must be divided by 100.  For
example, `35 % modern` becomes `0.35 fraction_modern`.  The definition does not
perform sampling, analytical, gas-exchange, contamination, or mixing
corrections.

The interpretation record embedded in the YAML is also available without
opening that file:

```python
scope = krypton81.scientific_scope
print(scope["included"])
print(scope["excluded"])
print(scope["source"]["title"])
```

The returned dictionary is a defensive copy: editing it cannot modify the
constructed tracer or its recorded provenance.

## Ideal chlorine-36

The suffix in `36Cl_ideal` is deliberate.  This tracer starts from
`1 fraction_initial` and applies the central 301,000-year half-life.  A measured
ratio must first be normalized by an independently justified initial ratio:

```text
fraction_initial = measured (36Cl/Cl) / justified initial (36Cl/Cl)
```

For example, a measured ratio of `2e-14` and an adopted initial ratio of
`8e-14` give `0.25 fraction_initial`.  PyAges does not determine whether the
adopted initial ratio is scientifically appropriate.

The ideal definition excludes changes in total chloride, underground
production and secular equilibrium, and the atmospheric nuclear-test pulse.
A field study that needs those processes must provide a study-specific model
and document its provenance.

## What the built-in definitions establish

| Definition | What is checked | What is not established |
| --- | --- | --- |
| `3H` / `3He_trit` | decay formula, shared input, conservation, units, calibration signature | helium correction model for every aquifer |
| `81Kr` | normalized input and ideal radioactive decay | validation against a real 81Kr dataset |
| `36Cl_ideal` | normalized input and ideal radioactive decay | a complete site-specific 36Cl age model |

The scientific constants and their IAEA sources are recorded in
`NOTICE-DATA.md` and in the corresponding tracer YAML files.
