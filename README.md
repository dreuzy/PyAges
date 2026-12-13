# PyAges

PyAges is a research codebase for groundwater age modeling and tracer-based
calibration using lumped-parameter models (LPMs), convolution operators, and
inference workflows (e.g., Metropolis-Hastings and simplex-based approaches).
It provides reusable scientific components in `pyages/` and site-specific
workflows in `sites/`, with examples and regression tests to support validation.

The public documentation is published at
[pyage-gw.readthedocs.io](https://pyage-gw.readthedocs.io/en/latest/). A source
checkout may be ahead of the last successful online build; the exact
documentation for uncommitted work is the version under `docs/` in that
checkout.

Project version: **PyAges 1.1.0rc3**. This is the current, untagged pre-release
candidate identity for the configuration, calibration, reporting, extension,
and code-quality work in this source tree; it is not the final 1.1.0 release.
Public interfaces, scientific workflows, and validation gates are documented
and tested. The exact source used for a calculation must be identified by the
Git commit until an annotated `1.1.0rc3` tag is created. The published
`1.1.0rc2` tag remains the immutable identity of the preceding candidate.

Developing from source? Start with the
[ten-minute developer setup](docs/dev/getting-started.md) and then follow the
[code tour](docs/dev/code-tour.md).

Release maturity follows this policy:

- **alpha**: exploratory behavior; features and interfaces may be incomplete;
- **beta**: intended features are usable and tested, but pre-1.0 interfaces may
  still change with a changelog entry;
- **release candidate**: proposed final artifact, changed only for blocking
  defects;
- **stable**: supported public contract, with compatibility managed according
  to semantic versioning.

The immutable article campaign, scientific archive, and original stable source
retain the `1.0` identity. Maintenance releases use their own patch tag without
moving or rewriting `1.0`; artifacts must be built from the exact clean commit
selected by the corresponding release tag after its gates pass.

The complete `1.0` article archive is preserved on Zenodo under the
version-specific DOI
[`10.5281/zenodo.22150863`](https://doi.org/10.5281/zenodo.22150863). See the
[citation guidance](docs/reference/citation.md) for the distinction between
the archived `1.0` campaign, the published `1.0.1` maintenance release, the
`1.0.2` maintenance release, tagged `1.1.0rc1` and `1.1.0rc2` candidates, and
current untagged `1.1.0rc3` candidate. Release changes
are recorded in the
[changelog](CHANGELOG.md) and the current
[configuration reference](docs/user-guide/configuration.md).

## Quick start

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Install the PyAges 1.1.0rc3 candidate from this checkout:

```bash
python -m pip install .
```

The separate `install/environment.yml` file records the Python 3.12 /
SciPy 1.14.1 direct scientific baseline used by the historical article
campaign; it is not a bit-for-bit lock or the PyAges 1.0 user environment. See
`install/README.md` for the two workflows.

Installing PyAges enables the `pyages` CLI:

```bash
pyages --version
pyages check
```

The distribution, Python import, and command all use the single identifier
`pyages`. The wheel contains the reusable library, its CLI,
and core model data. Repository examples and site studies remain in the Git
source tree. Stable package-index availability does not change the version of
this checkout. A prerelease artifact must be requested explicitly and should
be pinned to the candidate version under review.

Use `python -m pip install pyages` when deliberately selecting the newest
published stable compatible release. Once published, this candidate requires
an explicit prerelease request:

```
python -m pip install --pre pyages==1.1.0rc3
```

## Quickstart (fast, no source examples required)

After installing this checkout, generate a complete local example and run it:

```
pyages new config quickstart
pyages run quickstart/pyages.yaml
```

This creates a schema-3 YAML file and a small synthetic observation table. It
checks installation, input loading, workflow startup, output writing, and
provenance. Its scientific steps are disabled so the default run stays fast;
it is not a calibrated scientific result. Use `--kind temporal` to generate a
short variant that also exercises the temporal calculation path.

## Fixed-parameter calibration

Calibration can fit only a subset of an LPM's parameters. Put the parameters
that must retain a prescribed value under `calibration.fixed_parameters`; all
other parameters remain free for deterministic inversion, Simplex/FUQ, and
Metropolis--Hastings:

```yaml
calibration:
  fixed_parameters:
    shift: 10.0
```

For a complete run that fits `mu` while keeping the shifted-exponential
`shift` fixed, use:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_fixed_shift.yaml
```

For a known-truth binary mixture that fixes the component shapes and estimates
only their weight, use:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

See the [configuration reference](docs/user-guide/configuration.md#fixed-calibration-parameters)
for validation rules and output details.

## Multi-chain MH qualification

PyAges includes opt-in multi-chain Metropolis--Hastings with
dispersed starts, a separate proposal-tuning phase that learns one fixed covariance,
independent production streams, rank-normalized convergence diagnostics, and
qualification-gated pooling.

Two canonical source-checkout profiles are available:

```bash
pyages run examples/synthetic/lpm_recovery_single_date/lpm_recovery_single_date_multichain.yaml
pyages run examples/natural/ploemeur/exemple_ploemeur_multichain.yaml
```

The first checks recovery of known synthetic parameters. The second qualifies
convergence and fitted latent concentrations for the F09 2010 observations; it
does not provide known field parameter truth. Run both executable scientific
qualifications with:

```bash
python run_tests.py extensive
```

See the
[MCMC strategy and fallback guide](docs/user-guide/mcmc-strategies.md),
[multi-chain guide](docs/user-guide/multichain-mh.md),
[configuration reference](docs/user-guide/configuration.md),
[output contract](docs/reference/outputs.md), and
[qualification record](docs/reports/multichain-mh-qualification-2026-08-31.md).

Ordinary MH remains the primary method. The disabled-by-default adaptive
parallel-tempering fallback needs the optional backend:

```bash
python -m pip install "pyages[tempering]"
```

## Installation and execution

The installation in the quick start makes `import pyages` work from any
directory and enables the CLI:

```
pyages check
pyages list lpms
pyages run examples/natural/ploemeur/exemple_ploemeur.yaml
```

Contributors working from a source checkout should instead use the qualified
editable installation described in `install/README.md`.

The supported entry point is the installed `pyages` command. Direct execution
of repository files is not part of the public interface.

## CLI (pyages)

The CLI provides quick access to common workflows once the package is installed.

Main commands:
- `pyages check` : validate installation, data paths, LPM registry, tracers.
- `pyages list lpms|tracers` : list available models or recommended tracers;
  use `pyages list tracers --all --verbose` to inspect retained non-qualified
  definitions and their status.
- `pyages run <config.yaml>` : run the workflow declared by `workflow.kind`.
- `pyages new config <directory>` : create a self-contained synthetic quickstart.
- `pyages new lpm|tracer ...` : scaffold a new model or tracer template.

External tracer datasets can be installed as Python packages and discovered
through the same registry pattern as external LPMs. Built-in tracer definitions
carry separate implementation and scientific status metadata; non-qualified
definitions remain accessible by exact name for reproducibility but are hidden
from the ordinary catalogue. See `docs/user-guide/tracer-catalog.md` and
`docs/user-guide/external-tracers.md`.

Examples:
```
pyages check
pyages list lpms
pyages run examples/natural/ploemeur/exemple_ploemeur.yaml
pyages run examples/natural/ploemeur_temporal/ploemeur_temporal.yaml
pyages run --lpm exp_shifted --mh-nsteps 5000 --data-name mydata.txt --data-dir examples/my_site/data my_config.yaml
pyages run --lpm ig --mh-nsteps 2000 --data-file examples/my_site/data/ori_my_site_2005_2024.txt my_temporal.yaml
```

## Results directory

By default, results are written under:

```
<home>/results/PyAges
```

You can override the output root with an environment variable:

```
setx PYAGES_RESULTS_DIR "D:\results\PyAges"
```

(On Windows, `setx` persists across shells; for the current shell, also set
`$env:PYAGES_RESULTS_DIR = "D:\results\PyAges"`.)

## Repository layout (high level)

- `.github/`: continuous integration and repository governance
- `article/`: article reproduction cases, editorial audits, and dated archives
- `pyages/`: core library code (LPMs, tracers, convolution, calibration, config)
  - `pyages/lpm/`: lumped-parameter models, core distributions, and parameter I/O
  - `pyages/tracer/`: tracer chronologies and root tracer definitions
  - `pyages/convolution/`: convolution algorithms and tracer helpers
  - `pyages/concentrations/`: concentration data handling and time series helpers
  - `pyages/calibration/`: calibration methods, workflows, and objective functions
  - `pyages/config/`: validated configuration models, paths, and runtime helpers
  - `pyages/_plotting.py`: private plotting primitives shared across modules
- `data_core/`: shared model data for LPMs and tracers (not observations)
  - `data_core/data_lpm/`: LPM parameter files (`params.yaml`, domains, calibration ranges, priors, etc.)
  - `data_core/data_tracer/`: tracer chronologies and recharge series
  - `data_core/sources/`: provenance sources excluded from runtime packages
- [`sites/`](sites/README.md): site-specific workflows, data, and scripts
  (e.g., `ploemeur/`)
- [`examples/`](examples/README.md): runnable examples and their data
  (e.g., `holten/`, `ploemeur/`)
- `scripts/`: maintained repository entry points grouped by responsibility
  - `scripts/article/`: article campaigns, post-processing, and audits
  - `scripts/qualification/`: diagnostics and numerical qualification
  - `scripts/release/`: publication packages and archives
  - `scripts/maintenance/`: repository checks, cleanup, and inventory
  - `scripts/common/` and `scripts/windows/`: shared helpers and wrappers
- `tests/`: automated tests, fixtures, contracts, and golden references
- [`validation/`](validation/README.md): independent scientific and
  cross-software validation
- `docs/`: user, scientific, reference, maintainer, and report documentation
- `install/`: qualified environment and dependency constraints

## Data locations

- Core runtime data: `data_core/data_lpm/` and `data_core/data_tracer/`.
- Core-data source material: `data_core/sources/`; it is not a runtime
  dependency.
- Site observations: `sites/<site>/data/` (raw + curated datasets).
- Example datasets: `examples/<site>/data/`.
- Test fixtures: `tests/data/` (small files used by tests).

## Running site workflows (Ploemeur)

The Ploemeur workflow is parameterized by YAML files:

- `sites/ploemeur/params/ploemeur_full.yaml`
- `sites/ploemeur/params/ploemeur_observations.yaml`
- `sites/ploemeur/params/prior_pipeline_presets.yaml`

Run the workflow:

```
python -m sites.ploemeur.scripts.ploemeur_driver --params sites/ploemeur/params/ploemeur_full.yaml
```

If you omit `--params`, the driver defaults to
`sites/ploemeur/params/ploemeur_full.yaml`.

Key YAML sections:

- `workflows`: which prior pipeline presets to execute
- `observations`: wells, date ranges, and relative concentration errors
- `calibration`: MH step counts, sampling resolution, output sampling count
- `execution`: parallel options
- `lpm_models`: LPM model lists, optional per-well overrides, and LPM params directory

The LPM parameter directory can point to `data_core/data_lpm` or to a
site-specific directory such as `sites/ploemeur/params_lpm`.

## Running examples

Examples live under `examples/<site>/` and are normally launched from their
YAML configuration with `pyages run`. For instance, see:

- `examples/natural/ploemeur/exemple_ploemeur.yaml`
- `examples/natural/ploemeur_temporal/ploemeur_temporal.yaml`
- `examples/natural/holten/run_holten.py`

### Temporal calibration launcher (multi-date concentrations)

The temporal workflow runs any selected combination of deterministic inversion,
Simplex/forward uncertainty quantification, and Metropolis--Hastings on a
multi-date concentration file (``ori_*.txt``). Optional temporal plots and
parameter or concentration distributions are produced from completed
sample-generating methods:

```
pyages run examples/natural/ploemeur_temporal/ploemeur_temporal.yaml
```

Supported modes:
- `span`: single calibration over the full time span
- `successive`: one calibration per observation date

Test data note:
- `tests/concentrations/test_concentration_chronicles_smoke.py` reads
  `examples/natural/ploemeur_temporal/data/ori_ploemeur_F09_2005_2024.txt` as its
  input dataset.

## Tests and golden files

Tests are under `tests/`. Some checks are "golden" regressions that compare
aggregated outputs against stored values in `tests/golden/`.

Common commands:

```
python run_tests.py standard
python run_tests.py standard detail
python run_tests.py standard update
```

Run extensive tests (opt-in):

```
python run_tests.py extensive
```

## Contributing

Start with the
[ten-minute developer setup](docs/dev/getting-started.md), then use the
[code tour](docs/dev/code-tour.md) to find the implementation and focused tests
for a change. The complete contribution policy and scientific-change checklist
are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Workflows and diagnostics

The supported workflow entrypoints are:

- `pyages run`: single-date or temporal workflow selected by the YAML.
- `pyages.workflows.temporal`: canonical multi-date calibration workflow.
- `pyages check`: quick installation and data sanity check.

Repository-only research and benchmark commands are catalogued in
`scripts/README.md`; they are not public package entry points.

Expected outputs (under `<results_root>`):

- single-date workflow: `test_cases/<dataset_name>/`; method-specific plots and
  tables, including `concentration_times.png`, are written below
  `Metropolis_Hastings/` or `forward_uncertainty_quantification/`;
- temporal workflow:
  `<study_name>/<dataset_stem>/<mode>/<span_full-or-date>/<lpm_type>/`, where
  `study_name` defaults to `temporal`; deterministic and Simplex/FUQ results use
  named method subdirectories, while historical MH calibration tables remain
  directly in the LPM directory. Optional MH presentation files use the
  `Metropolis_Hastings/` child directory.

## Notes

This is a research codebase; outputs and workflows evolve. If you change
behaviour intentionally, update the associated tests and golden files to keep
the regression suite stable.

The supported public surface and compatibility policy are documented in
`docs/reference/public-api.md`. Release changes are recorded in
`CHANGELOG.md`.

## License

PyAges is distributed under the CeCILL 2.1 license. The complete authoritative
texts are included in French in
[`LICENSE`](https://github.com/dreuzy/PyAges/blob/main/LICENSE) and in English in
[`LICENSE.en`](https://github.com/dreuzy/PyAges/blob/main/LICENSE.en). Source
files carry the SPDX identifier `CECILL-2.1`.

Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS).
Jean-Raynald de Dreuzy is the principal author and contributor. See
[`COPYRIGHT`](https://github.com/dreuzy/PyAges/blob/main/COPYRIGHT) for the
complete authorship and rights notice,
[`LICENSE`](https://github.com/dreuzy/PyAges/blob/main/LICENSE) and
[`LICENSE.en`](https://github.com/dreuzy/PyAges/blob/main/LICENSE.en) for the
license terms,
[`NOTICE-DATA.md`](https://github.com/dreuzy/PyAges/blob/main/NOTICE-DATA.md) for
the separate provenance and terms of the data distributed with the project,
and
[`THIRD_PARTY_NOTICES.md`](https://github.com/dreuzy/PyAges/blob/main/THIRD_PARTY_NOTICES.md)
for the direct dependency licence audit.
