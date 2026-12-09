# Testing

PyAges separates fast software checks, scientific regression tests,
cross-software validation, and release smoke tests. No single number describes
all of these layers. The generated {doc}`test-inventory` is the current
collection summary; pytest collection remains the authoritative detailed
list.

## Contributor feedback profiles

Two dependency-free repository commands group the normal checks:

| Profile | Command | Contents |
|---|---|---|
| Quick | `python -m scripts.maintenance.check_dev quick` | Installed dependency and metadata consistency, Ruff lint/format, package-wide Pyright, qualified docstrings, licensing, and architecture boundaries |
| Full | `python -m scripts.maintenance.check_dev full` | Quick profile plus generated inventory, standard tests, and a clean strict Sphinx HTML build |

Run focused pytest paths while implementing; the quick profile deliberately
contains no test suite. Run the full profile before a pull request. Feedback
times depend on the machine, but quick should take seconds or tens of seconds,
full normally takes several minutes, and the opt-in extensive qualification may
take hours.

For a reproducible microbenchmark of the model-space plotting factorization,
run:

```bash
python -m scripts.maintenance.benchmark_model_space
```

The JSON output compares posterior preparation once per panel with preparation
once per method. It records the table size, method count, panel count, repeat
count, median timings, and preparation counts. Compare results only on the same
host and environment; the benchmark documents a local performance effect and
does not impose a timing threshold in CI.

## Test scopes

| Scope | Command | When to run |
|---|---|---|
| Standard suite | `python run_tests.py standard` | Every pull request and local code change |
| Detailed standard suite | `python run_tests.py standard detail` | Diagnosing a failure or reviewing parametrized cases |
| Extensive suite | `python run_tests.py extensive` | Scientific changes, golden changes, scheduled weekly qualification, and releases |
| Coverage | `python run_tests.py coverage` | Changes that add behavior or alter tested paths |
| Repository coverage report | `python run_tests.py repository-coverage` | Periodic audit of package, scripts, sites, examples, and validation code; reporting only |
| pandas compatibility | CI `pandas-compatibility` job | Changes to tables, data types, indexing, assignment, or serialization |
| TracerLPM validation | `python run_tests.py validation` | Changes to LPM mappings, tracer observations, comparison logic, or the adapter |
| Test collection | `python run_tests.py collect` | Inspecting the exact standard-suite node IDs without executing them |
| Golden update | `python run_tests.py standard update` | Only after independently justifying an intentional numerical-contract change |

Static typing covers the complete `pyages` package, all Python helpers under
`examples/`, maintained study code under `sites/`, the TracerLPM code under
`validation/`, and the shared and maintenance tools under `scripts/common/`
and `scripts/maintenance/`, plus the article, qualification, and release tools
under `scripts/article/`, `scripts/qualification/`, and `scripts/release/`.
`python -m pyright` checks exactly this configured surface. New modules below
those directories are included automatically. Correct diagnostics by
clarifying the relevant runtime contract or annotation; do not silence them
with broad ignores merely to make the command pass.

The direct pytest equivalents used by GitHub Actions are:

```bash
python -m pytest -q
python -m pytest -q --run-extensive
python -m pytest -q --cov=pyages --cov-branch --cov-report=term-missing --cov-report=xml --cov-fail-under=85
python run_tests.py repository-coverage
python -m pytest -q validation/tracerlpm/benchmark/tests
python -m pytest --collect-only -q tests
```

On Windows hosts where long paths are not enabled, the historical Ploemeur
golden can exceed the legacy path limit when pytest chooses a long temporary
root. Give that run a dedicated short base directory; pytest owns and may
clear this directory:

```powershell
python -m pytest -q --run-extensive --basetemp "$env:TEMP\pyages-t"
```

The pandas compatibility job runs the standard suite on the supported 2.2.3
lower bound with `FutureWarning` promoted to errors. It then repeats the suite
with future string inference and Copy-on-Write diagnostics enabled. The normal
Python matrix and coverage job exercise the qualified pandas 3 version from
`install/constraints.txt`.

A test scope is mandatory; modifiers such as `detail` and `update` cannot be
used alone. The standard suite collects extensive tests but skips them unless
`--run-extensive` is present. It is therefore not the complete scientific
qualification by itself.

The enforced 85% threshold applies to the maintained installable `pyages`
package. The broader repository report also measures research orchestration,
site-specific code, examples, and validation tools, writes
`repository-coverage.xml`, and deliberately has no pass/fail threshold. Report
the two percentages separately: a low-frequency research script is not the
same maintenance surface as the public package, but it should not remain
invisible in quality audits.

## Extension test recipes

Use the checker and the focused pytest surface together. The checker exercises
the installed integration boundary; pytest supplies deeper scientific and
regression evidence.

| Extension | Minimum focused commands | Additional evidence before acceptance |
| --- | --- | --- |
| Built-in LPM | `pyages check lpm NAME`; `python -m pytest -q tests/lpm tests/convolution` | Analytical or limiting identities, independent quadrature or reference values, reviewed parameter domains and goldens |
| External LPM | In the provider environment: provider `pytest`, `pyages list lpms`, and `pyages check lpm NAME` | Provider-owned scientific references and installed-package smoke test; run PyAges plugin-boundary modules when changing the core contract |
| Built-in or project tracer | `pyages check tracer NAME [--directory ROOT]`; `python -m pytest -q tests/tracer tests/convolution` | Cited input chronology, unit and transformation audit, analytical decay/production checks, representative convolution values |
| External tracer | In the provider environment: provider `pytest`, `pyages list tracers`, and `pyages check tracer NAME` | Installed single-date and temporal workflow smoke tests plus provider-owned scientific references |

Finish a PyAges source contribution with
`python -m scripts.maintenance.check_dev full`. Brackets in the command table
mark an optional argument; do not type the brackets themselves.

## Traceability matrix

This matrix explains why each family exists and how it contributes evidence.
It complements the generated module-by-module {doc}`test-inventory`.

| Qualification area | Contract and purpose | Test locations | Scope and CI | Evidence or reference | Important limit |
|---|---|---|---|---|---|
| Repository and public API | Protect metadata, manifests, documented imports, paths, cleanup, and repository-wide contracts | Root `tests/test_*.py` modules | Standard suite; package and documentation jobs add non-pytest evidence | {doc}`../reference/public-api`, package metadata, manifest schema | Passing tests do not guarantee backward compatibility for an undocumented interface |
| LPM analytical behavior | Verify distributions, normalization, moments, mixtures, parameter files, registries, and generated values | `tests/lpm/` | Standard suite | Analytical identities and accepted compact golden values | The sampled parameter combinations are not the full mathematical domain |
| Tracers and convolution | Verify decay, distributed inputs, concentration chronicles, convolution identities, settings, and tracer coupling | `tests/tracer/`, `tests/concentrations/`, `tests/convolution/` | Standard suite | Analytical invariants and independent high-accuracy calculations described in {doc}`../science/validation` | Numerical agreement is tolerance- and grid-dependent |
| Calibration and inference | Protect objectives, priors, proposals, parameter grids, initialization, diagnostics, fallback routing, and public calibration APIs | `tests/calibration/`, `tests/workflows/test_runtime_mh.py` | Standard suite; the dependency-audit job installs pyPESTO and runs the real tempered-backend test; selected cases require `--run-extensive` | Synthetic cases, proposal qualification, posterior and support contracts | The short backend test proves integration and serialization, not convergence rescue for a field case |
| Installed interfaces and workflows | Exercise validated configuration, CLI behavior, plotting runtime, installed single-date execution, and wheel use outside the checkout | `tests/config/`, `tests/cli/`, `tests/workflows/`; package smoke test | Standard suite plus Conda and package CI jobs | CLI contract, quickstart configuration, result-manifest schema | The Linux runner does not cover every operating system or interactive backend |
| Examples and field cases | Detect changes in runnable examples and qualify known-truth recovery or field-data coherence where possible | `tests/examples/`, `tests/ploemeur/` | Standard suite; synthetic recovery and selected single-date, prior-active, and temporal Ploemeur cases require `--run-extensive` | Reviewed golden fixtures, the maintained multi-chain qualifications, published or internally consistent case data, {doc}`../science/case-studies` | Known-truth recovery applies only to the versioned synthetic realization; a converged field posterior is not a ground-truth parameter validation |
| Reproducibility orchestration | Verify article registries, campaign preparation, qualification helpers, paths, and resumable execution contracts | `tests/scripts/` | Standard suite; complete campaigns run through documented reproduction commands | {doc}`../science/reproducibility`, case manifests, checksums, and expected artifacts | Unit tests cannot replace absent raw chains, external archives, or independent review |
| TracerLPM cross-software validation | Verify parameter mappings, inputs, observations, reference outputs, pilots, comparisons, and robustness summaries | `validation/tracerlpm/benchmark/tests/`; `validation/tracerlpm/tests/` | Dedicated `TracerLPM validation` Python job; .NET build and tests run in a separate CI job | Benchmark README, reference fixtures, mapped synthetic cases | CI does not run the proprietary Excel/XLL integration or rank optimizer quality |

### Built-in LPM distribution evidence

The generic registry, moment, and convolution suites cover every registered
model. Extended distribution families also have focused evidence:

| Module | Purpose |
| --- | --- |
| `tests/lpm/test_extended_distribution_families.py` | Analytical special cases, limiting regimes, support behavior, normalization, and parameter validation for beta-bounded, generalized-gamma, truncated-Lomax, and smooth shape-free families |
| `tests/examples/test_extended_lpm_families.py` | The published extended-family example remains executable and produces the documented summary |
| `tests/lpm/test_continuous_partial_moments.py` | Analytical partial first moments agree with independent quadrature across continuous models |
| `tests/convolution/test_convolution_scientific.py` | Distribution-independent constant, affine, truncation, mixture, and strategy contracts |

### External LPM extension evidence

External-model support crosses ordinary unit, packaging, and workflow
boundaries. Review these complementary modules when that public contract
changes:

| Module | Purpose |
| --- | --- |
| `tests/lpm/test_lpm_plugins.py` | Entry-point metadata, public imports, lazy loading, conflicts, invalid providers, overrides, and provenance |
| `tests/lpm/test_lpm_checks.py` | Common checker behavior for valid models and deliberately broken probability or strategy contracts |
| `tests/lpm/test_external_lpm_example.py` | Temporary package builds and installations, CLI checks, generated templates, plugin tests, and workflow-manifest provenance |
| `tests/data_io/test_lpm_params.py` | Complete parameter-schema acceptance and rejection rules |
| `tests/cli/test_cli.py` | Generated source layout, metadata, dependency floors, and editable starter content |

Passing these tests establishes technical integration. Scientific acceptance
still requires analytical identities, limiting regimes, and trusted reference
values owned by each external model package.

### External tracer extension evidence

External tracer packages cross the registry, packaged-data, convolution, and
workflow boundaries. Review these complementary modules when that public
contract changes:

| Module | Purpose |
| --- | --- |
| `tests/tracer/test_tracer_plugins.py` | Public author API, lazy entry-point loading, successful multi-tracer packages, conflicts, invalid providers, explicit-directory overrides, and portable provenance |
| `tests/tracer/test_tracer_checks.py` | Canonical data validation and scalar/vector numerical response checks |
| `tests/tracer/test_tracer_template.py` | Source/plugin CLI semantics, generated variants, publication metadata, test dependencies, provenance scaffold, and numerical starter tests |
| `tests/tracer/test_external_tracer_plugin.py` | Temporary package installation, CLI discovery/checking, provider tests, and installed single-date plus temporal workflow provenance |
| `tests/tracer/test_external_tracer_documentation.py` | Guide, maintained example, packaging, and runnable-smoke synchronization |
| `tests/workflows/test_temporal_tracer_sources.py` | Temporal path resolution and propagation of explicit tracer roots |

Passing these tests establishes technical integration. The provider remains
responsible for citations, representative recharge histories, units,
transformations, decay or production assumptions, and independent scientific
reference values.

See {doc}`../science/validation` for what each scientific qualification layer
does and does not establish. Repository-only research entry points are listed
in `scripts/README.md`; they are not automatically tests merely because they
produce scientific output.

## Description levels

Test intent is documented at four complementary levels:

1. this page records the family-level purpose, evidence, execution scope, and
   limitations;
2. {doc}`test-inventory` records every collected module, its generated short
   purpose, type, case count, and extensive-case count;
3. `python run_tests.py collect` exposes every parametrized pytest node ID;
4. test names, parametrization IDs, docstrings, fixtures, and assertions remain
   the authoritative description of an individual case.

Descriptions are intentionally not copied into a manually maintained list of
hundreds of node IDs. That list would drift as parametrization changes. The
inventory generator fails when a new test area has no declared contract, and
CI fails when the generated inventory is stale.

## Discovering the exact tests

Use pytest rather than a manually maintained list of hundreds of parametrized
node IDs:

```bash
python run_tests.py collect
python -m pytest --collect-only -q -m extensive tests
python -m pytest --collect-only -q validation/tracerlpm/benchmark/tests
```

The repository keeps a generated summary in {doc}`test-inventory`. Regenerate
it after adding, deleting, moving, parametrizing, or re-marking tests:

```bash
python -m scripts.maintenance.generate_test_inventory
```

CI verifies the committed summary without rewriting it:

```bash
python -m scripts.maintenance.generate_test_inventory --check
```

## Golden files

Golden tests detect a change relative to an accepted output; they do not prove
that either the old or new value is scientifically correct. Never update a
golden file only to make CI green.

Before using `update`:

1. identify the equation, input, tolerance, seed, or public contract that
   intentionally changed;
2. compare against an analytical invariant, independent calculation,
   cross-software result, or reviewed scientific expectation;
3. run the affected test without updating and inspect the difference;
4. regenerate only the relevant reference values;
5. document the justification and numerical effect in the pull request;
6. run the standard and extensive scopes applicable to the change.

Small golden fixtures live under `tests/golden/` or beside their field/example
test support. Large scientific results belong in the qualified archive and
must be referenced by immutable manifests rather than copied into the test
tree.

## Writing and selecting tests

- Put reusable package behavior under the closest `tests/<area>/` directory.
- Mark genuinely slow scientific cases with `@pytest.mark.extensive`; do not
  use the marker to hide an unstable test.
- Keep tests deterministic by fixing seeds and documenting tolerances.
- Prefer analytical or independently prepared expectations over copying the
  implementation result.
- Exercise public behavior through installed interfaces when packaging or CLI
  behavior matters.
- Add or update documentation when a test establishes a user-visible or
  scientific contract.

The Excel/XLL integration is not exercised by the Linux CI runner. CI compiles
the .NET adapter and validates the Python-side benchmark infrastructure; full
Excel integration requires the qualified Windows host described in
{doc}`releasing`.
