(external-tracer-plugins)=
# External tracer-data packages

Use an external tracer package when a recharge history belongs to a study,
laboratory, or independently released dataset rather than to the PyAges source
tree. The package contains data only: PyAges retains loading, interpolation,
decay, production, convolution, conflict handling, checking, and provenance.

A successful integration check proves that the files can be consumed safely.
It does not establish the accuracy, representativeness, or scientific relevance
of the recharge history.

## Choose the right location

| Need | Recommended mechanism |
| --- | --- |
| Contribute a generally useful tracer to PyAges | Add it under `data_core/data_tracer`; see {doc}`adding-tracer` |
| Reuse and version a dataset independently | Build an external package with this guide |
| Use unpublished files for one study | Set `tracers.data_directory` in that study's YAML |

Installed packages are normally the easiest option for reuse: observation
files contain the public tracer name, while Python packaging records where its
data live.

## 1. Generate a starter

Choose the data shape closest to the intended tracer:

```console
# Dated atmospheric or recharge history
pyages new tracer my_tracer --layout plugin

# Dated history with a radioactive half-life field
pyages new tracer my_radioactive_tracer --layout plugin --with-decay

# Constant recharge, without recharge.csv
pyages new tracer my_constant_tracer --layout plugin --no-chronicle
```

Names may contain letters, digits, underscores, hyphens, and dots, and must
start with a letter or digit. Prefer lowercase `snake_case` for portable Python
and packaging identifiers.

The first command creates:

```text
pyages-tracer-my-tracer/
|-- DATA_PROVENANCE.md
|-- LICENSE
|-- pyproject.toml
|-- README.md
|-- examples/
|   |-- observations.tsv
|   `-- smoke.yaml
|-- src/
|   `-- pyages_tracer_my_tracer/
|       |-- __init__.py
|       |-- definition.py
|       `-- data_tracer/
|           `-- my_tracer/
|               |-- my_tracer.yaml
|               `-- recharge.csv
`-- tests/
    `-- test_tracer.py
```

Read the generated README before editing. It identifies the placeholders that
must be replaced before publication.

## 2. Replace the illustrative data

For a dated history, keep the canonical columns and strictly increasing,
unique decimal years:

```yaml
# my_tracer.yaml
unit: pptv
recharge: true
```

```text
date,concentration
1950.0,0.0
1970.0,0.5
1990.0,1.0
2010.0,0.8
```

For constant recharge, omit the CSV and give the supported date interval:

```yaml
unit: arbitrary
recharge: false
recharge_constant: 1.0
datemin: 1900.0
datemax: 2100.0
```

Optional response terms belong in the same YAML file:

```yaml
half_life: 12.32       # years; mutually exclusive with decay_mean_lifetime
production_rate: 0.0  # concentration units per year
```

Record the original data source, transformation method, units, spatial scope,
and citation in the package README and recharge-file comments. Add tests using
published or independently calculated reference values; do not retain the
generated numbers as scientific evidence.

The complete field reference and additional stable, radioactive,
production, and constant examples are in {doc}`adding-tracer`.

## 3. Install and verify

From the generated project:

```console
python -m pip install -e ".[test]"
pyages list tracers
pyages check tracer my_tracer
python -m pytest
pyages run examples/smoke.yaml
```

The generated project declares the `test` extra used above. Its smoke performs
one inexpensive forward calculation; it validates packaging, discovery,
numerical construction, and manifest provenance, not calibration or scientific
validity.

Editable installation records the entry-point metadata while keeping the data
files editable. Restart long-running Python processes after installing,
removing, or renaming a provider because resolved definitions are cached within
the process.

These checks answer different questions:

| Check | Question answered |
| --- | --- |
| `pyages list tracers` | Is the installed advertisement visible and free of name conflicts? |
| `pyages check tracer my_tracer` | Can PyAges construct and exercise the packaged data? |
| `python -m pytest` | Do provider-specific data and response values match trusted references? |
| `pyages run examples/smoke.yaml` | Do installed discovery and a small forward calculation cross the workflow and manifest boundary? |

## 4. Use the tracer normally

No plugin import and no `tracers.data_directory` field are required. The
observation table selects the installed provider by name:

```text
element	concentration	error	unit	date
my_tracer	0.5	0.05	pptv	2010
```

The same rule applies to both workflow kinds:

```yaml
# Single-date selection
workflow:
  kind: single_date
data:
  name: observations.tsv
  year: 2010
  data_dir: .
```

```yaml
# Temporal selection; the table may contain several dates
workflow:
  kind: temporal
  mode: span
data:
  file: observations.tsv
  error_rel: 0.2
```

Programmatic construction uses the stable tracer facade:

```python
from pyages.tracer import build_tracer

tracer = build_tracer("my_tracer")
print(tracer.unit)
print(tracer.provenance.scientific_sha256)
```

## Entry-point contract

One entry point advertises one public tracer name:

```toml
[project.entry-points."pyages.tracers"]
"my_tracer" = "my_package.definition:definition"
```

The target is an immutable data-root definition:

```python
from importlib.resources import files
from pathlib import Path

from pyages.tracer import TracerDefinition

DATA_DIRECTORY = Path(str(files(__package__) / "data_tracer"))
definition = TracerDefinition(data_directory=DATA_DIRECTORY, api_version=1)
```

`data_directory` is the root containing the public-name directory, not that
directory itself. Package YAML and CSV resources explicitly in the wheel:

```toml
[tool.setuptools.package-data]
my_package = ["data_tracer/*/*.yaml", "data_tracer/*/*.csv"]
```

External packages must import `TracerDefinition` and `build_tracer` from the
stable `pyages.tracer` facade, not from implementation modules beneath it.

## Provide several tracers from one package

Place each tracer below the shared root and declare one entry point per public
name:

```text
data_tracer/
|-- tracer_north/
|   |-- tracer_north.yaml
|   `-- recharge.csv
`-- tracer_south/
    |-- tracer_south.yaml
    `-- recharge.csv
```

```toml
[project.entry-points."pyages.tracers"]
"tracer_north" = "my_package.definition:definition"
"tracer_south" = "my_package.definition:definition"
```

Both advertisements may target the same `TracerDefinition` because the public
entry-point name selects its subdirectory. Use separate definition objects only
when the data roots differ.

## Resolution and override rules

`build_tracer("my_tracer")` considers built-in data and installed entry-point
metadata. Exactly one provider must claim the name. PyAges reports
built-in/plugin and plugin/plugin collisions instead of choosing by
installation order. Names differing only by case also conflict, which keeps
behavior portable across filesystems.

Catalogue listing does not import provider modules. The selected definition is
imported only during construction or checking.

An explicit directory is authoritative:

```python
tracer = build_tracer("my_tracer", directory="study-data/tracers")
```

```yaml
tracers:
  data_directory: study-data/tracers
```

That root must contain `my_tracer/my_tracer.yaml`. In explicit-directory mode,
PyAges does not inspect installed conflicts or fall back to plugin or built-in
data. Omit the section, or use `null`, for normal registry resolution.

## Provenance and manifests

Factory-built tracers expose `tracer.provenance`. It records the origin,
provider distribution and version, entry-point target, API version, exact
YAML/CSV hashes, and normalized scientific signature. Absolute source paths
are excluded.

Single-date and temporal result manifests record the same information for each
observed tracer. Provider identity is not part of calibration target identity:
two packages containing identical effective data describe the same scientific
target, while an effective data change changes its signature.

## Verification and release checklist

`pyages check tracer` verifies packaging, construction, provenance, canonical
CSV columns, finite values, strictly increasing unique dates, and finite
scalar/vector responses. It does not validate a citation or scientific model.

Before releasing a provider:

1. replace every generated value and metadata placeholder;
2. add source citations and trusted numerical expectations;
3. complete the data-provenance record and include the chosen license;
4. run the checker, provider tests, and smoke workflow;
5. run `python -m build` and inspect the wheel for YAML and CSV resources;
6. install the built wheel in a clean environment and repeat the checks;
7. bump the provider version whenever released data change.

## Troubleshooting

### The tracer is not listed

Confirm that the package and `pyages` command use the same Python environment:

```console
python -m pip show pyages
python -m pip show pyages-tracer-my-tracer
```

Then inspect `[project.entry-points."pyages.tracers"]`, reinstall the package,
and restart the Python process.

### The YAML or CSV is missing after installation

Check the `tool.setuptools.package-data` rule and inspect the built wheel. The
required layout is
`data_tracer/<public-name>/<public-name>.yaml`, with `recharge.csv` beside it
when `recharge: true`.

### The name is reported as a conflict

Two providers, or one provider and a built-in tracer, advertise the same name.
Uninstall or rename one provider. PyAges intentionally has no first-installed
or last-installed winner.

### The check passes but results are not scientifically credible

The integration checker cannot validate data provenance, regional
representativeness, unit conversions, or decay assumptions. Add cited
provider-specific tests and subject the data preparation to scientific review.

## Maintained examples

`examples/templates/external_tracer_plugin` is an independently installable
package with runnable single-date and temporal workflows. The PyAges test suite
installs both that example and a freshly generated package into isolated
targets, then exercises entry-point discovery, checking, numerical
construction, and workflow provenance for both workflow kinds.
Separate generator tests cover constant-recharge and radioactive-decay
variants.
