# Continuous integration

GitHub Actions is the canonical continuous-integration service for PyAges. The
workflow files remain the executable source of truth, while this page explains
their intent, triggers, outputs, and failure semantics. Validation workflows
use read-only repository permissions. Package publication is confined to two
manual, environment-protected jobs with OpenID Connect identity tokens; no
workflow modifies Git references.

## Workflow overview

| Workflow | Triggers | Purpose |
|---|---|---|
| [CI](https://github.com/dreuzy/PyAges/actions/workflows/ci.yml) | Pull requests targeting `main` or `release/**`, pushes to those branches, version tags matching `*.*`, and manual dispatch | Fast required checks for every supported Python version, packaging, documentation, and validation infrastructure |
| [Scheduled dependency audit](https://github.com/dreuzy/PyAges/actions/workflows/dependency-audit.yml) | Every Tuesday at `04:23 UTC` and manual dispatch | Recreate the exact qualified environment, check known vulnerability advisories, and report newer releases for maintainer review |
| [Extensive tests](https://github.com/dreuzy/PyAges/actions/workflows/extensive-tests.yml) | Manual dispatch, every Monday at `01:17 UTC`, and pull requests changing selected calibration, LPM, workflow, configuration, data, example, test, or workflow paths | Run the opt-in scientific qualifications when their target or executable evidence can change |
| [Release candidate](https://github.com/dreuzy/PyAges/actions/workflows/release-candidate.yml) | Manual dispatch for an existing release tag matching the package version | Build one candidate, smoke-test the same wheel on all supported Python versions, run the extensive qualification, and archive its evidence from that exact tag |
| [Publish package](https://github.com/dreuzy/PyAges/actions/workflows/publish-package.yml) | Manual dispatch for an existing GitHub Release tag and a selected package index | Verify the existing release assets and their SHA-256 digests, then publish the unchanged files through the protected `testpypi` or `pypi` environment |

The weekly extensive run starts at 02:17 in metropolitan France during winter
time and 03:17 during summer time. GitHub may send failure notifications at
those hours. A notification identifies the workflow run, branch, commit, and
failed job; always inspect a later run on the same branch before assuming that
the default branch is still failing.

## Standard CI jobs

The standard workflow runs the following independent jobs and then a final
gate:

| Job | Main checks | Result or artifact |
|---|---|---|
| `Ruff` | `ruff check`, `ruff format --check`, maintained-surface Pyright, package-wide and qualified research docstrings, licensing, architecture boundaries, generated test inventory | Lint, formatting, package/example/validation/helper type contracts, API prose, dependency direction, metadata, and test documentation must be current |
| `Dependency audit` | Exact direct-pin verification for every extra, `pip check`, the real pyPESTO fallback integration test, `pip-audit` | Declared, qualified, and installed dependencies agree; the optional backend runs; the installed graph is consistent; no published advisory is known |
| `Conda environment` | Create `install/environment.yml`, install PyAges without dependency replacement, exercise CLI discovery | Conda environment and packaged entry points are usable |
| `Tests (Python …)` | Standard pytest suite on Python 3.12, 3.13, and 3.14 | Supported-version compatibility |
| `Windows filesystem and CLI contracts` | Atomic writes, staged-result commands, and result-manifest operations on Python 3.12 | Windows path, locking, publication, and cleanup behavior remains executable |
| `Coverage` | Standard suite with branch measurement | XML artifact retained for 14 days; total coverage must be at least 85% |
| `TracerLPM validation` | Dedicated benchmark tests under `validation/tracerlpm/benchmark/tests` | Mapping, reference-data, and comparison infrastructure remains valid |
| `.NET build and tests` | Build the TracerLPM runner and run its no-Excel tests with .NET 8 | The adapter compiles with Windows targeting enabled and its batch, error, tolerance, and report-writing contracts remain valid |
| `Documentation` | Strict Sphinx HTML build and external-link check | HTML artifact retained for 14 days; warnings and unignored broken links fail the job |
| `Package` | Build wheel and source distribution, run `twine check`, install the wheel outside the checkout, exercise CLI and quickstart | Distribution artifact retained for 14 days |
| `CI gate` | Require every preceding job to succeed | Single required branch-protection status |

Jobs have explicit maximum durations so a stalled runner cannot consume the
full GitHub Actions default: 15 minutes for Ruff and dependency audit; 20
minutes for documentation, package, .NET, and the targeted Windows contracts;
30 minutes for Conda, Python tests, coverage, and TracerLPM validation; and 5
minutes for the final CI gate.

The `CI gate` does not perform an additional scientific test. It deliberately
fails when any prerequisite fails, is cancelled, or is skipped. Consequently,
a notification can report both the original failed job and `CI gate`; these
are not two independent defects.

Runs for the same workflow and Git reference are grouped. A newer standard CI
run cancels an older in-progress run for that reference. Extensive and release
candidate runs are not cancelled by a newer run.

## Extensive scientific tests

The extensive workflow installs the qualified development environment and
runs:

```bash
python -m pytest -q --run-extensive \
  --basetemp "$RUNNER_TEMP/pyages-extensive-$GITHUB_RUN_ID"
```

The CI base directory is deliberately under the runner's external temporary
root, not below the checkout. This both gives pytest an existing parent and
prevents temporary test trees from changing repository-root and provenance
semantics.

The marker is opt-in. The same tests are collected by the standard suite but
skipped unless `--run-extensive` is present. The workflow is scheduled for
early-morning capacity, can be dispatched explicitly, and runs on pull requests
whose selected paths can change the scientific target or its qualification
evidence. See {doc}`testing` for the test taxonomy and
{doc}`../science/validation` for the qualification strategy.

Those pull-request paths include every file under ``pyages/``; the project and
qualified-environment metadata; LPM and tracer runtime data; Python, notebook,
YAML, tabular inputs, and workbooks under ``examples/``; the complete
``sites/ploemeur/`` study tree; the USGS and qualification scripts; and every
test. A change to a scientific implementation, executable example, study
input, test, or evidence packager therefore cannot silently bypass this
workflow.

After pytest succeeds, the job builds one wheel and one sdist, then runs:

```bash
python -m scripts.qualification.build_ci_multichain_archive \
  --basetemp "$RUNNER_TEMP/pyages-extensive-$GITHUB_RUN_ID" \
  --dist-dir dist \
  --output .artifacts/multichain-qualification-draft.zip
```

The wrapper does not accept a best-effort subset. It discovers exactly the four
expected qualified terminal manifests below that pytest base directory:

- synthetic shifted-exponential recovery;
- natural Ploemeur F09 shifted-exponential qualification;
- natural Ploemeur F09 prior-active `ig_shifted` qualification;
- Ploemeur temporal shifted-exponential qualification.

For each result, the wrapper finds the YAML actually written and executed by
the extensive test, matches its SHA-256 to the configuration digest in the
terminal manifest, and rejects missing, duplicate, invalid, or additional
qualified results. It then supplies the four canonical extensive tests and
their four `docs/examples/` qualification reports, plus the freshly built wheel
and sdist, to the generic archive builder. Its default `draft` mode is used by
the scheduled workflow. The workflow supplies a unique `candidate_id` made
from the Actions run and commit, while `target_release` is derived from the
running package's final base version. The draft publication record is therefore
explicitly labelled `pretag-candidate`; it cannot be confused with a tagged
RC. The resulting ZIP is byte-inventoried, contains nested
result-manifest validation and
`CHECKSUMS.sha256`, and has an adjacent ZIP SHA-256 sidecar. Draft mode is
intentional for the scheduled untagged branch run. The same strict four-case
wrapper accepts `--mode publishable --expected-tag <version>` after all four
qualifications have been rerun from that exact clean tagged HEAD; it also
requires an output path outside the repository. See
{doc}`releasing` for that promotion boundary.

The job uses `if: always()` to upload all four executed YAML files, all four raw
result trees, the draft ZIP, and its sidecar as
`multichain-scientific-evidence-<run-id>` for 30 days. If pytest fails, raw or
partial trees remain available but the distribution and
archive steps do not run. If strict discovery or archive validation fails, the
job fails and still uploads the raw trees; an absent ZIP therefore cannot be
mistaken for complete qualification evidence. Missing upload paths produce a
warning rather than masking the original failure. This is temporary CI storage,
not a durable publication archive.

## Release candidate validation

The release candidate workflow accepts an existing protected tag. It checks
release metadata and the exact installed qualified direct/tool versions,
including the `tempering` extra, and runs the real short pyPESTO integration
test. It builds the distributions once, uploads them as a temporary artifact,
then installs the same wheel with `pyages[tempering]` and loads the backend from
outside the checkout on Python 3.12, 3.13, and 3.14. In parallel, Python 3.12
runs the complete opt-in extensive suite from that exact tagged source. The
scientific job then downloads those unchanged distributions and builds the publishable
multi-chain qualification archive from the same checkout, tag, test outputs,
wheel, and source archive. Its `candidate_id` equals the annotated tag and its
`target_release` is the package's final base version. The final gate requires
the build, every wheel smoke test, and this archived scientific qualification
to succeed. The tag also triggers the standard CI workflow; release approval
requires both `CI gate` and `Release candidate gate` to succeed for the same
commit. The workflow has `contents: read` permission only:
tag creation, package publication, GitHub Release creation, and deletion
remain maintainer actions. The complete procedure is in {doc}`releasing`.

## Package publication

The package publication workflow never builds a distribution. It checks out
the requested tag, verifies the release identity, downloads the wheel and
source archive already attached to that GitHub Release, and compares each
download with the digest recorded by GitHub. A temporary Actions artifact
transfers only those verified files to one isolated publishing job.

The `testpypi` and `pypi` jobs receive `id-token: write` only at job scope and
authenticate through Trusted Publishing. They receive no repository write
permission and use no long-lived PyPI token. The `pypi` GitHub environment
requires maintainer approval. See {doc}`releasing` for the one-time publisher
identity and the required TestPyPI-first sequence.

## Reproducing checks locally

Install the qualified core contributor environment first; add `docs` for the
full local profile:

```bash
python -m pip install --upgrade -r install/bootstrap-constraints.txt
python -m pip install -c install/constraints.txt -e ".[dev,docs]"
```

The maintained local profiles are:

```bash
python -m scripts.maintenance.check_dev quick
python -m scripts.maintenance.check_dev full
python -m scripts.maintenance.check_dev portability
```

`portability` is the second-computer software gate: it requires every exact
qualified optional dependency and adds the TracerLPM benchmark contracts to
the full profile. Expensive scientific runs and machine-specific Excel/XLL
qualification remain explicit release steps rather than hidden inside this
developer command.

The underlying commands used across independent CI jobs are:

```bash
python -m pip check
python -m scripts.maintenance.check_project_metadata --check-installed --extra dev
python -m ruff check .
python -m ruff format --check .
python -m pyright
python -m scripts.maintenance.check_qualified_docstrings
python -m scripts.maintenance.check_licensing
python -m scripts.maintenance.check_architecture
python run_tests.py standard
python run_tests.py coverage
python run_tests.py validation
python -m scripts.maintenance.generate_test_inventory --check
python -m sphinx -W --keep-going -b html docs docs/_build/html
python -m sphinx --keep-going -b linkcheck docs docs/_build/linkcheck
```

The standard and scheduled dependency audits install every optional group,
including `tempering`, and add
`--require-qualified-versions`. That stricter option checks exact direct and
packaging-tool pins rather than only accepted compatibility ranges. Its final
`pip list --outdated` step is informative: a newer release starts a maintainer
review but does not make a qualified environment fail automatically. See
{doc}`dependencies` for the meaning and limits of these checks.

The docstring command checks the complete installed package and intentionally
covers more than that package. It also checks the shared provenance, MCMC, and
reporting helpers, the multichain archive implementation, the extracted
Holten/Ploemeur diagnostics, and the maintained HYP-26-0172 run/product
modules. Historical one-off scripts remain under normal Ruff checks until
their responsibilities are similarly isolated.

The HTML build keeps `-W`: every warning produced from our own documentation is
therefore an error to correct. The external-link build deliberately omits
`-W`, because an unreachable third-party server is not a documentation syntax
error.

Sphinx still returns a failure for either a broken link or a network timeout.
The CI job retries the same cached linkcheck once. If the second attempt also
fails, `scripts.maintenance.check_linkcheck_results` reads Sphinx's JSON report:
it accepts a report containing only timeouts, but rejects a broken link, a mix
of broken links and timeouts, or an unreadable report. Thus a temporary outage
is visible in the log without making an otherwise valid release depend on a
remote site's availability. Publisher endpoints known to reject automated
clients remain narrowly listed in `docs/conf.py`.

Conda, wheel isolation, and .NET exercise different environments and must not
be inferred solely from a successful editable-install test run.

## Maintaining the workflow contract

When a workflow job, supported Python version, trigger, schedule, command,
coverage threshold, permission, or retained artifact changes:

1. update this page in the same pull request;
2. update {doc}`testing` if test selection changes;
3. regenerate {doc}`test-inventory` when collection changes;
4. update `CONTRIBUTING.md` or {doc}`releasing` when the contributor or release
   procedure changes;
5. preserve read-only defaults unless a separately reviewed operation requires
   a narrower temporary write permission.
