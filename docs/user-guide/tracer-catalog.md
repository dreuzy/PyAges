# Tracer catalogue and scientific status

PyAges separates two questions that must not be confused:

- `implementation_status` says whether the packaged definition is complete
  and technically tested;
- `scientific_status` says how its numerical response may be interpreted;
- `recommended_for_age_inference` controls whether a built-in is shown in the
  ordinary recommended catalogue.

Passing `pyages check tracer` is therefore necessary but is never proof that a
tracer is suitable for a particular aquifer. Site conditions, sampling,
contamination, gas exchange, geochemical reactions, mixing, and the selected
LPM remain part of the study-specific interpretation.

## Discovering definitions safely

The ordinary catalogue lists built-in definitions recommended for age
inference and installed external providers:

```console
pyages list tracers
```

Inspect every retained definition, including non-qualified built-ins, with:

```console
pyages list tracers --all --verbose
```

An exact non-qualified name remains accessible for reproducibility. Direct
construction emits a warning; acknowledge it only after reading the definition
and its `scientific_scope`:

```python
from pyages.tracer import build_tracer

linear_demo = build_tracer("Li", acknowledge_nonqualified=True)
print(linear_demo.scientific_status)
print(linear_demo.scientific_scope)
```

This acknowledgement suppresses the warning. It does not qualify the model or
change its calculation.

## Packaged catalogue

`recommended` means that the definition may appear in the ordinary catalogue.
It does not mean that it is universally applicable.

| Definition | Implementation | Scientific status | Recommended | Intended interpretation |
| --- | --- | --- | --- | --- |
| `3H` | tested | qualified | yes | Dated tritium recharge history with radioactive decay |
| `cfc11`, `cfc12`, `cfc113` | tested | qualified | yes | Dated atmospheric input histories |
| `sf6` | tested | qualified | yes | Dated atmospheric input history |
| `kr85` | tested | qualified | yes | Simplified, cited atmospheric input history with decay |
| `14C_NH`, `14C_SH` | tested | qualified | yes | Hemisphere-specific carbon-14 histories with decay |
| `14C` | tested | idealized | yes | Constant 100 pmC initial activity with decay |
| `39Ar` | tested | idealized | yes | Normalized constant initial activity with decay |
| `81Kr` | tested | idealized | yes | Normalized ideal radioactive-decay response |
| `36Cl_ideal` | tested | idealized | yes | Ideal initial-ratio decay without site corrections |
| `SO4` | tested | illustrative | **no** | Stable constant-response numerical example |
| `NO3` | **incomplete** | site-specific | **no** | Inactive legacy placeholder; response is zero |
| `Li` | tested | idealized | **no** | Synthetic linear accumulation response |

The precise input-data provenance and redistribution notes are in the
repository-level `NOTICE-DATA.md`. The status fields are also stored in each
constructed tracer's provenance record.

## Why SO4 is illustrative only

The packaged sulfate definition has a constant recharge concentration of
10 mg/L, no decay, and no underground production. Its response is therefore

\[
C_{SO_4}(a)=10\ \mathrm{mg/L}
\]

for every water age \(a\). For a normalized age distribution \(g(a)\),

\[
\int C_{SO_4}(a)g(a)\,da = 10\ \mathrm{mg/L}.
\]

It cannot distinguish two LPMs or constrain groundwater age by itself. Real
sulfate concentrations can also reflect mineral dissolution, sulfide oxidation,
sulfate reduction, source mixing, and redox evolution. Sulfate concentration
and sulfur/oxygen isotopes can be useful source or process tracers in a defined
hydrogeological setting, but that is not the model bundled here. See the
[USGS discussion of redox evolution](https://pubs.usgs.gov/sir/2020/5127/)
and [Gu et al. (2008)](https://doi.org/10.1111/j.1745-6584.2008.00437.x).

Use `SO4` only as a constant-response implementation example. A scientific
sulfate contribution needs sourced input data, an explicit chemical and
isotopic quantity, applicable geochemical assumptions, and independent
validation.

## Why NO3 is incomplete

The active nitrate YAML selects no recharge input, no constant input, and no
production. Its current response is exactly zero for every age. The adjacent
legacy chronicle, linear, and sigmoidal text files are not selected by the
runtime definition. Their spatial provenance is unresolved, and `mg/L` is not
identified as mass of nitrate or mass of nitrogen; those conventions differ by
a factor of approximately 4.43.

Nitrate can provide information about recharge history when a local input
history is known, but denitrification, unsaturated-zone delay, land-use history,
and mixing must be justified. Published studies commonly combine nitrate with
independent age tracers rather than treat nitrate concentration as a universal
clock. See the [USGS nitrate and groundwater-age assessment](https://pubs.usgs.gov/sir/2010/5100/)
and [Böhlke and Denver (1995)](https://doi.org/10.1029/95WR01584).

`pyages check tracer NO3` deliberately fails. Before any future qualification,
one sourced site-specific input must be selected, its chemical basis and units
must be explicit, reactive processes must be addressed, and representative
observations must be validated independently.

## Why Li is an ideal linear clock

The packaged Li definition has no recharge term, no decay, and a constant
accumulation rate \(q=1\ \mathrm{mol\,L^{-1}\,year^{-1}}\). It computes

\[
C_{Li}(a)=q a.
\]

Its convolution is consequently proportional to mean water age. This makes it
useful for synthetic sensitivity and calibration tests, but it does not
describe a universal lithium production mechanism.

Real dissolved lithium and lithium isotope composition depend on lithology,
mineral dissolution, secondary-mineral formation, sorption, temperature,
salinity, and mixing. They may indicate water--rock interaction or residence
time in a locally calibrated system; they are not transferable through one
universal rate. Examples include
[Edmunds et al. (2003)](https://doi.org/10.1016/S0883-2927(02)00189-0)
and [Wanner et al. (2017)](https://doi.org/10.1016/j.gca.2016.11.003).

Use `Li` only as the documented ideal linear-accumulation model. A real Li
definition needs a site-specific release model, units of concentration per
time, initial recharge concentration, process limitations, uncertainty, and
validation against independent residence-time evidence.

## Minimum record for a publishable tracer

A tracer intended for scientific inference must document:

1. the measured quantity and unambiguous unit, including chemical or isotopic
   basis;
2. the exact response equation and time unit;
3. the recharge history or production model and persistent source citation;
4. spatial and temporal applicability;
5. transformations, interpolation, extrapolation, and uncertainty;
6. included and excluded reactions or exchange processes;
7. independent numerical or observational validation;
8. implementation and scientific status, reviewer, and review date.

The contributor gate and status-transition procedure are maintained in
{doc}`../dev/tracer-qualification`.
