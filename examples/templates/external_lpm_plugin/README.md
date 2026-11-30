# Complete external LPM plugin example

This directory is a standalone Python package. It provides `bounded_power`, a
bounded power-law transit-time distribution implemented directly with NumPy,
without `scipy.stats`. The example keeps the model code, packaged parameter
schema, entry point, and scientific tests together.

## Try the example

From this directory, run:

```console
python -m pip install -e ".[test]"
pyages list lpms
pyages check lpm bounded_power
pytest
```

The editable installation records the `pyages.lpms` entry point from
`pyproject.toml`. Listing models reads that metadata without importing the
plugin. PyAges imports `model:definition` only when `bounded_power` is built or
checked.

The YAML `init` values are calibration starts. `build_lpm()` preserves the
constructor defaults until a caller explicitly invokes
`load_initial_parameters()` or a calibration method selects its start.
Units must match the constructor exactly without surrounding whitespace, and
an optional `prior.unit` must equal the parameter unit. Each model instance
keeps the YAML snapshot loaded at construction.

## Read the files in this order

1. `pyproject.toml` declares the package, dependencies, entry point, and YAML
   package data.
2. `src/pyages_lpm_bounded_power/model.py` contains every probability method and
   the small `LpmDefinition` registration object.
3. `src/pyages_lpm_bounded_power/data_lpm/bounded_power/params.yaml` defines
   domains, calibration ranges, initial values, proposal steps, and priors.
4. `tests/test_model.py` checks exact analytical values and the partial moment
   required by continuous convolution.

## Start a different plugin

Generate a fresh project instead of copying names by hand:

```console
pyages new lpm my_model --layout plugin --base root
```

Use `--base scipy` when a suitable `scipy.stats` distribution already exists.
The generated `root` project is a complete continuous example. Discrete and
mixed laws use the same public `LpmBase` starting point but must replace its
continuous strategy and method family. Whichever base you choose, replace the
starter formulas, parameter ranges, and tests with scientifically justified
values before using the model in a study.

See `docs/user-guide/external-lpm-quickstart.md` for the shortest guided path
and `docs/user-guide/external-lpm-models.md` for the complete plugin contract.
