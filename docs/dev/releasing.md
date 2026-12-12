# Releasing PyAges

Releases are built from a clean, reviewed commit. Generated scientific output
is not mixed with source changes unless it is an intentional golden fixture or
published reference artifact.

The test scopes and GitHub jobs referenced below are defined in
{doc}`testing` and {doc}`ci`.

The role and handoff expectations are defined in {doc}`maintainership`. Before
a public minor or major release, confirm that the continuity drill is recorded
for the exact candidate. A solo maintainer may perform this review from a fresh
clone and clean environment. If another contributor is available, an external
review is preferred but is not a release prerequisite.

## Release-candidate sequence

The first two candidates for the next minor release use the PEP 440 versions
and exact Git tags `1.1.0rc1` and `1.1.0rc2`; neither is the final `1.1.0`
release. Both annotated tags are already published and must remain immutable.
The second candidate identifies commit
`52e47944bd9d62d2cfe3ed8ed423cbaf7b062f2d`. All corrections made after that
commit belong to `1.1.0rc3`, which is currently an untagged pretag candidate.
To prepare it:

1. integrate the intended corrections on the dedicated candidate branch and
   resolve every tracked and untracked file intentionally;
2. keep the package, citation, README, changelog heading, article reproduction
   profiles, and active documentation aligned at `1.1.0rc3` (the development
   classifier remains beta for an RC);
3. transfer a pretag candidate identified by its full commit and candidate ID,
   then pass the second-computer gate below;
4. run the complete release gate below from the resulting clean commit;
5. only after those gates pass, create the annotated tag `1.1.0rc3` on that
   exact commit and dispatch the read-only **Release candidate** workflow with
   the same tag;
6. retain all candidates' distributions and qualification archives without
   moving, deleting, or reusing either tag.

Corrections found after a candidate tag is published produce a new clean commit
and the next RC tag. The
final release is a separate `1.1.0` commit and tag, with its stable classifier
and final release metadata. A candidate tag is never renamed or force-moved to
become the final release.

## Pretag candidates and the second-computer gate

The package may already report `1.1.0rc3` while the final candidate commit is
still being assembled. Until the annotated tag exists, such an artifact is a
**pretag candidate**, not a release candidate that can be published. Identify
each transferred build with a review identifier such as
`rc3-pretag-c001`, the full Git SHA, and the final target `1.1.0`. A later
untagged commit becomes `c002`. The RC number is already `rc3` because `rc2`
has been tagged; the candidate number does not advance again unless `rc3` is
also tagged.

The draft qualification archive records this distinction in its publication
record:

```text
artifact_status: pretag-candidate
candidate_id: rc3-pretag-c001
target_release: 1.1.0
publishable: false
```

Its environment directory contains normalized `pip freeze --all`, `pip list`
JSON, the result of `pip check`, runtime/platform metadata, and the three
qualified input files from `install/`. These are an exact description of the
tested environment, not a universal cross-platform lock.

Before tagging, push the candidate branch so the full SHA can be fetched on a
second computer. On that computer, use a checkout path different from the
first machine and perform the following gate from a fresh clone. Do not copy a
virtual environment or a previous result directory.

```powershell
git fetch origin
git checkout --detach <full-candidate-sha>
git status --porcelain=v1 --untracked-files=all

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:PYTHONNOUSERSITE = "1"
python -m pip install --upgrade -r install/bootstrap-constraints.txt
python -m pip install -c install/constraints.txt -e ".[dev,docs,examples,tempering]"
python -m scripts.maintenance.check_dev portability
```

The status command must produce no output. The portability profile checks the
exact qualified direct and bootstrap versions, the installed dependency graph,
static contracts, standard tests, strict documentation, and the TracerLPM
benchmark contracts. Then run the expensive scientific qualification with an
external pytest directory, build fresh distributions, and seal a non-publishable
candidate archive:

```powershell
$candidate = "rc3-pretag-c001"
$evidence = "D:\pyages-candidates\$candidate"
New-Item -ItemType Directory -Force $evidence | Out-Null

python -m pytest -q --run-extensive `
  --basetemp "$evidence\pytest"
python -m build --outdir "$evidence\dist"
python -m scripts.qualification.build_ci_multichain_archive `
  --basetemp "$evidence\pytest" `
  --dist-dir "$evidence\dist" `
  --mode draft `
  --candidate-id $candidate `
  --target-release 1.1.0 `
  --output "$evidence\pyages-$candidate-multichain-qualification.zip"
python -m scripts.qualification.build_multichain_archive verify `
  "$evidence\pyages-$candidate-multichain-qualification.zip"
```

Also compile the Windows/.NET adapter and run the machine-specific Excel/XLL
qualification when TracerLPM evidence is in scope. Compare candidate inputs by
SHA-256 and scientific outputs by their declared semantic hashes or numerical
tolerances. A different checkout root must not alter case counts, selected
inputs, or scientific summaries. Record the second machine's full SHA,
platform, commands, archive sidecar, and verdict. The pretag gate is complete
only when both machines identify the same source and input hashes and neither
procedure depends on a path from the first computer.

## Release gate

1. Stop or finish processes that write inside the checkout.
2. Confirm that every modified, deleted, and untracked file is intentional.
   Install the qualified packaging tools with
   `python -m pip install --upgrade -r install/bootstrap-constraints.txt`, then
   install the qualified direct dependency set with
   `python -m pip install -c install/constraints.txt -e
   ".[dev,docs,examples,tempering]"`.
   Run `python -m scripts.maintenance.check_project_metadata --check-installed
   --extra dev --extra docs --extra examples --extra tempering
   --require-qualified-versions` to
   verify that declarations, pins, documentation installation, release
   identity, and installed versions agree. The article-reproduction
   environment is stricter in a different way: its direct versions must match
   `install/environment.yml` exactly.
3. Update `pyages/_version.py`, `CITATION.cff`, `CHANGELOG.md`, and the
   development-status classifier together. Confirm that README and Sphinx show
   the same release and follow {doc}`versioning-citation`. The tag must equal
   the package version exactly, without a `v` prefix; the historical article
   release uses `1.0` and maintenance releases use their patch version.
4. Run the standard suite:

   ```bash
   python -m ruff check .
   python -m ruff format --check .
   python -m scripts.maintenance.check_qualified_docstrings
   python -m pytest -q
   python -m pytest -q validation/tracerlpm/benchmark/tests
   python -m pytest -q --cov=pyages --cov-branch --cov-report=term-missing --cov-fail-under=75
   python -m sphinx -W --keep-going -b html docs docs/_build/html
   python -m sphinx -E -a --keep-going -b linkcheck docs docs/_build/linkcheck || \
     python -m sphinx --keep-going -b linkcheck docs docs/_build/linkcheck || \
     python -m scripts.maintenance.check_linkcheck_results docs/_build/linkcheck/output.json
   ```

   The first link check starts from a fresh Sphinx environment; the second
   reuses its cache and retries remote failures. If both fail, the final command
   accepts only a report whose failures are network timeouts. Any link reported
   as broken still fails the release check. The link checker may also encounter
   publisher bot protection. Any permanent exclusion must target one verified
   URL exactly; do not ignore an entire DOI or publisher domain.

5. Run the extensive scientific suite before a public release:

   ```bash
   python -m pytest -q --run-extensive
   ```

6. On the qualified Windows/.NET host, compile the TracerLPM adapter:

   ```powershell
   dotnet build validation/tracerlpm/src/TracerLpmRunner/TracerLpmRunner.csproj -c Release -p:Platform=x64
   ```

   This checks the adapter itself; Excel/XLL integration remains a separate,
   machine-specific qualification because it requires Microsoft Excel and the
   authorized TracerLPM installation.

7. Build and validate both distribution formats:

   ```bash
   python -m scripts.maintenance.clean_release_artifacts
   python -m build
   python -m twine check dist/*
   python -m zipfile -l dist/*.whl
   ```

   The default cleanup preserves test caches, documentation builds, coverage
   files, local editor settings, and scientific results. Maintainers may use
   `python -m scripts.maintenance.clean_release_artifacts --include-caches` for a deeper
   reproducible-artifact cleanup, including nested project `__pycache__`
   directories and TracerLPM `bin/`/`obj/` outputs. This option still never
   removes `results/`, `.claude/`, or `.vscode/`.

   Confirm that `dist/` contains exactly one wheel and one source archive and
   that both filenames carry the intended release version.

   Install that wheel with its optional tempered backend in a clean environment
   outside the checkout, then verify both the lazy backend import and the
   installed-only first-run contract:

   ```bash
   python -m pip install "pyages[tempering] @ file:///absolute/path/to/dist/pyages-<version>-py3-none-any.whl"
   python -c "from pyages.calibration.methods.mh.tempered import _load_pypesto; _load_pypesto()"
   pyages check
   pyages new config quickstart
   pyages run quickstart/pyages.yaml
   ```

   Require `quickstart/results/quickstart/observations.tsv/result_manifest.json`
   with `status: complete`. The CI and release-candidate workflow repeat this
   check on every supported Python version.

8. Install the wheel in a new virtual environment and, from outside the
   checkout, run:

   ```bash
   pyages --version
   pyages check
   pyages list lpms
   pyages list tracers
   PYAGES_RESULTS_DIR=/tmp/pyages-smoke pyages run /path/to/checkout/examples/templates/quickstart_single.yaml
   ```

   Confirm that the smoke result contains `result_manifest.json` with schema
   version 2.

9. Create an annotated tag equal to the package version on the exact reviewed
   commit. For the historical `1.0` tag, verify its local and remote commit
   explicitly because an earlier tag with that name was deleted. Push any tag
   only after the protected `main` checks and extensive suite pass, and never
   move it afterward.
10. Dispatch the read-only GitHub Actions **Release candidate** workflow for
    that tag. Download its `release-distributions-<tag>` and
    `multichain-qualification-<tag>` artifacts and verify their digests locally.
    The workflow validates one build on every supported Python version and
    builds the scientific archive from that same tagged commit; it cannot
    modify repository contents or publish packages.
11. Attach the validated wheel and source archive to a GitHub Release. Dispatch
    the **Publish package** workflow for that exact tag and select `testpypi`.
    The workflow downloads those existing release assets, verifies their
    metadata and GitHub-recorded SHA-256 digests, and publishes them unchanged.
    After installation and smoke validation from TestPyPI, dispatch the same
    workflow with `pypi` and approve its protected environment. Never rebuild
    between destinations.
12. For an archived scientific release, mint the version DOI from that exact
    tagged artifact. Only after the DOI resolves and its metadata has been
    checked, add it to `CITATION.cff`, validate the CFF, and update the article
    citation and reproducibility manifests. Never publish a placeholder DOI.
13. Confirm that Read the Docs built the exact released commit, then open the
    public pages rather than relying only on the local Sphinx build. For tracer
    changes, verify at least:

    - `https://pyage-gw.readthedocs.io/en/latest/user-guide/radioactive-tracer-pairs.html`;
    - `https://pyage-gw.readthedocs.io/en/latest/api/generated/pyages.tracer.html`;
    - `https://pyage-gw.readthedocs.io/en/latest/reference/public-api.html`.

    These pages must present `pyages.tracer` as the user import facade. A
    successful local build cannot update the public site; publication requires
    the documentation service to receive and build the committed revision.

## Archive a multi-chain qualification

`scripts.qualification.build_ci_multichain_archive` packages the four canonical
multi-chain qualifications independently of the historical article/tag-1.0
archive machinery. It rejects a missing, duplicate, invalid, or additional
qualified case. The lower-level `build_multichain_archive` command remains
available for explicitly non-canonical review bundles. Every supplied result
tree must have a complete
`result_manifest.json` whose artifact inventory matches byte for byte. Each MH
directory must record `qualification_status=qualified`, qualified pooling, at
least two retained chain tables, and multi-chain provenance. A supplied YAML
must match every configuration digest recorded by the result manifests.

After running the extensive suite with an explicit `--basetemp` and building
the wheel and sdist, build a review archive. Draft is the wrapper default:

```bash
python -m scripts.qualification.build_ci_multichain_archive \
  --basetemp /path/to/external-pytest-basetemp \
  --dist-dir dist \
  --mode draft \
  --candidate-id rc3-pretag-c001 \
  --target-release 1.1.0 \
  --output /path/to/pyages-multichain-qualification-draft.zip
```

A draft is always marked **not publishable** in its README and manifest. It
records the Git commit, tags, dirty status, tracked binary diff, and untracked
file inventory. The embedded Git archive contains committed `HEAD`; untracked
source is listed but cannot be reconstructed unless it was also supplied as an
explicit YAML, test, report, or environment file.

After the release commit is clean and carries the annotated tag exactly equal
to the PyAges version, rerun the four extensive qualifications from that tag,
rebuild the distributions, then build the publishable archive with:

```bash
python -m scripts.qualification.build_ci_multichain_archive \
  --basetemp /path/to/external-pytest-basetemp \
  --dist-dir dist \
  --mode publishable \
  --expected-tag <version> \
  --candidate-id <version> \
  --target-release 1.1.0 \
  --output /path/to/pyages-<version>-multichain-qualification.zip
```

The publishable output path must be outside the source repository. Publishable
mode checks the Git state both before assembly and immediately before sealing.
It refuses a dirty worktree, missing or lightweight tag, a tag different from
the runtime version, any result not produced from that exact clean HEAD,
mismatched result versions, or wheel/sdist metadata for another build. The
archive contains the four qualified result trees,
protocol YAML and executable tests, reports, exact wheel and sdist, a Git source
archive, runtime metadata, normalized `pip freeze`, a complete file inventory,
and `CHECKSUMS.sha256`. ZIP member order, timestamps, permissions, JSON ordering,
and compression are fixed so identical inputs on the same qualified environment
produce identical bytes. The adjacent `.zip.sha256` sidecar checks the complete
container's integrity; it is not an origin signature.

Verify both the sidecar and every nested evidence layer before transfer or
deposit:

```bash
python -m scripts.qualification.build_multichain_archive verify \
  /path/to/pyages-<version>-multichain-qualification.zip
```

Verification rejects unsafe POSIX or Windows paths, symlinks, missing or
additional members, altered hashes, non-qualified result metadata, and result
artifacts that no longer match their original terminal manifests. Keep the ZIP
and its sidecar together. This generic qualification archive does not replace the
article reproduction archive or its DOI-specific bundle.

## Trusted Publishing setup

PyPI and TestPyPI use separate accounts and publisher registries. Before the
first publication, add a pending Trusted Publisher on each index with the
following exact identity:

| Field | PyPI | TestPyPI |
|---|---|---|
| PyPI project name | `pyages` | `pyages` |
| GitHub owner | `dreuzy` | `dreuzy` |
| GitHub repository | `PyAges` | `PyAges` |
| Workflow filename | `publish-package.yml` | `publish-package.yml` |
| GitHub environment | `pypi` | `testpypi` |

Create the publishers at
<https://pypi.org/manage/account/publishing/> and
<https://test.pypi.org/manage/account/publishing/>. The GitHub environments
must accept deployments from the protected default branch only. The `pypi`
environment must require maintainer approval; `testpypi` may run without an
approval gate. Do not create or store an API token for this workflow.

Dispatch the workflow from `main` with the exact release tag, first to
TestPyPI and then to PyPI. Verify the installed TestPyPI package and compare
the hashes reported by both runs before approving PyPI. Package-index versions
are immutable, so a failed or incorrect upload cannot be replaced under the
same version.

The validation workflows retain read-only repository permissions. Only the
two isolated package publishing jobs can request short-lived OpenID Connect
identity tokens, and neither receives repository write permission. Release
creation, tag creation, and deletion remain deliberate maintainer actions.
Actions artifacts are not the permanent scientific archive.
