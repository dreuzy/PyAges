# Complete external tracer plugin example

This directory is a standalone Python package. It provides `example_tracer`
as data only; PyAges keeps control of loading, interpolation, decay,
production, convolution, conflict handling, and provenance.

## Try the complete path

From this directory, run:

```console
python -m pip install -e ".[test]"
pyages list tracers
pyages check tracer example_tracer
python -m pytest
pyages run examples/smoke.yaml
pyages run examples/temporal-smoke.yaml
```

The `pyages.tracers` entry point is read without importing this package during
normal catalogue listing. PyAges imports `definition` only when the tracer is
selected or checked. Both smoke workflows discover it from the tracer name in
their observation tables; no plugin-specific import or data path is needed.
The single-date smoke performs an inexpensive forward calculation. The
temporal smoke performs a small deterministic inversion over two dates.

The workflows write result manifests below `examples/results/` and
`examples/tr/`. Their `tracer_provenance` entries record the provider, version,
entry point and data hashes without embedding the local installation path. The
short temporal output names keep this portable inside deeply nested Windows
test directories.

## Read the files in this order

1. `src/pyages_tracer_example/data_tracer/example_tracer/example_tracer.yaml`
   selects the concentration unit and recharge mode.
2. `src/pyages_tracer_example/data_tracer/example_tracer/recharge.csv` contains
   the dated recharge history.
3. `pyproject.toml` declares the entry point and includes both data files in
   built distributions.
4. `DATA_PROVENANCE.md` demonstrates the information that a real provider must
   record for its scientific values.
5. `src/pyages_tracer_example/definition.py` points PyAges at the packaged data
   root; it contains no scientific implementation.
6. `tests/test_tracer.py` checks installed discovery, response values and
   provenance.
7. `examples/` demonstrates single-date and temporal workflow boundaries.

## Adapt the example

Keep the root layout `data_tracer/<public-name>/<public-name>.yaml`. Replace
the illustrative unit and recharge series, add source citations, and extend
the tests with trusted values relevant to the new tracer. For radioactive or
constant-recharge variants, generate purpose-built starters:

```console
pyages new tracer radioactive_demo --layout plugin --with-decay
pyages new tracer constant_demo --layout plugin --no-chronicle
```

The generated recharge values are illustrative. Replace them with sourced,
scientifically reviewed data before using the package in a study.

To start a separate project without copying identifiers by hand:

```console
pyages new tracer my_tracer --layout plugin
```

The complete contract, multi-tracer package declaration, workflow examples,
and troubleshooting guide are in
`docs/user-guide/external-tracers.md` in the PyAges repository.
