# Scripts

Quick entrypoints for manual runs and sanity checks. These are **not** pytest
tests; they are intended for interactive use when validating workflows.

## Common usage

Activate the environment first:

```bash
conda activate pyages
```

Then run a script from the repository root, for example:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur.yaml
pyages run examples/natural/ploemeur_temporal/ploemeur_temporal.yaml
pyages run examples/templates/quickstart_single.yaml
pyages run examples/templates/quickstart_temporal.yaml
python -m scripts.qualification.run_system_check
python -m scripts.qualification.run_system_check --params configs/system_check.yaml
python -m scripts.qualification.run_calibration_benchmark
python -m scripts.qualification.benchmark_shifted_exponential_discretization
python -m scripts.qualification.independent_shifted_exponential_grid
python -m scripts.maintenance.benchmark_model_space
```

### Example parameters

Single-date workflows (YAML-driven):

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur.yaml
python -m examples.natural.holten.run_holten
```

Temporal workflows (multi-date concentrations):

```bash
pyages run examples/natural/ploemeur_temporal/ploemeur_temporal.yaml
```

## Output location

Results are written under the configured results root. By default:

```
<home>/results/PyAges
```

You can override this with `PYAGES_RESULTS_DIR` (see the root `README.md`).

### Local artifacts

For new temporary work, group outputs under the Git-ignored `.artifacts/`
directory. Use a short task name or date below the relevant directory:

- `.artifacts/build/` for package builds and test installations.
- `.artifacts/docs/` for local Sphinx builds and link checks.
- `.artifacts/qualification/` for temporary test and qualification outputs.
- `.artifacts/experiments/` for exploratory runs.
- `.artifacts/scratch/` for other temporary files.

Use the output option provided by the command when choosing one of these
paths. Remove temporary builds, caches, and test environments when their
checks are complete. Preserve outputs that support a published result in a
versioned scientific archive with a manifest and checksums, as described in
the [article reproducibility guide](https://github.com/dreuzy/PyAges/blob/main/article/README.md).

## Script overview

The maintained entry points are grouped by responsibility:

```text
scripts/
├── article/        # article campaigns, figures, post-processing, audits
├── qualification/  # system checks and numerical qualification
├── release/        # publication packages and archives
├── maintenance/    # repository metadata, licensing, cleanup, inventory
├── common/         # shared implementation helpers
└── windows/        # Windows wrappers
```

Historical manifests retain the paths recorded when they were produced. New
commands and active configuration use the grouped module paths below.

| Family | Maintained modules | Purpose |
| --- | --- | --- |
| Diagnostics and qualification | `scripts.qualification` | Fast environment checks, calibration comparison, MH proposal qualification, and generic qualification archives |
| Article campaigns, post-processing, and audit | `scripts.article` | Complete or focused campaigns; figures, tables, and audit reports |
| Publication archives | `scripts.release` | Build and validate publication-facing artifacts |
| Repository maintenance | `scripts.maintenance` | Run quick/full contributor gates; check architecture, metadata, licensing, and qualified-surface docstrings; benchmark model-space preparation; clean artifacts; and refresh test documentation |
| Shared helpers | `scripts.common` | Reusable provenance, reporting, plotting, and launcher helpers; not primary CLIs |

Invoke a module as `python -m scripts.<family>.<module> --help` when it exposes a CLI.
The complete article campaign below is the canonical high-level entry point.

`python -m scripts.maintenance.benchmark_model_space` compares the former
per-panel posterior preparation with the shared one-time preparation. Its
deterministic synthetic data and median timings make repeated local comparisons
straightforward; timings remain specific to the host and are not a scientific
qualification or a CI pass/fail threshold. Use `--json-output <path>` to retain
one result with its dimensions.

### Dependency and metadata check

`python -m scripts.maintenance.check_project_metadata` checks that project,
qualified pip and bootstrap pins, historical Conda runtime declarations,
documentation installation, naming, and release identity agree. Add
`--check-installed --extra dev` to inspect the compatible direct packages in
the running interpreter. After installing all optional groups, the stricter
CI form is:

```bash
python -m scripts.maintenance.check_project_metadata \
  --check-installed --extra dev --extra docs --extra examples \
  --require-qualified-versions
```

The final option compares installed direct packages, `pip`, `setuptools`, and
`wheel` with their exact qualified pins. See `docs/dev/dependencies.md` before
changing a constraint: a qualified direct baseline is not a complete
platform-specific lock file.

### Multi-chain qualification archive

`python -m scripts.qualification.build_multichain_archive` builds and verifies
a generic, reproducible qualification ZIP from one or more qualified result
trees. It is deliberately separate from `scripts.release` and the historical
article/tag-1.0 archive. The builder requires the protocol YAML, executable
tests, reports, and exactly one wheel plus one sdist; it also captures the Git
source and runtime environment.

`python -m scripts.qualification.build_ci_multichain_archive` is the canonical
four-profile wrapper used by extensive CI and releases. Draft is its default;
`--mode publishable --expected-tag <version>` preserves the same exactly-four
discovery contract, binds every result to that clean tagged HEAD, and requires
an output path outside the source repository.

Use `build --mode draft` for review evidence from an untagged or dirty checkout.
The draft manifest and README expose those blockers and are never labelled
publishable. Use `build --mode publishable --expected-tag <version>` only from a
clean commit carrying that exact annotated version tag. `verify ARCHIVE.zip`
checks the ZIP sidecar, `CHECKSUMS.sha256`, complete member inventory, nested
result-manifest hashes, and qualified multi-chain status. See
`docs/dev/releasing.md` for the full commands and archive contract.

### USGS adaptive-tempering qualification

The USGS tempering scripts are release-qualification tools, not an implicit
runtime path. Install the optional backend in an isolated environment before
using them; the qualified constraint selects pyPESTO 0.8.0:

```powershell
python -m venv ..\pyages-runs\venv-tempering
..\pyages-runs\venv-tempering\Scripts\python -m pip install --upgrade -r install\bootstrap-constraints.txt
..\pyages-runs\venv-tempering\Scripts\python -m pip install -c install\constraints.txt -e ".[dev,tempering]"
```

`scripts.qualification.run_usgs_tempered_campaign` creates the full,
restartable qualification campaign. Monitor it with
`scripts.qualification.monitor_usgs_tempered_campaign`; pass `--recover` only
when a documented recovery of interrupted work is intended. The supervisor is
available for a separately configured detached launch.

After the full campaign, `run_usgs_tempered_ess_extension` can extend selected
cases in stages and stops a case as soon as it passes the USGS gates. Its
default `ess_extension` plan contains the original seven difficult cases;
`--plan-set priority_a` selects the separately recorded 16-case priority set.
The registered recovery workflow additionally exposes `recovery_likely`,
`recovery_pilot`, `recovery_accessible`, the promoted production set, and the
final bounded `recovery_hard` set. Their selection and stopping rules are
recorded in `docs/reports/usgs_remaining_42_recovery_campaign_2026-12-07.md`
and `docs/reports/usgs_hard_remaining_campaign_2026-12-08.md`.
The plan is an explicit CLI choice and is frozen in the output protocol. A
portable Windows launcher is provided:

```powershell
.\scripts\qualification\launch_usgs_tempered_ess_extension.ps1 `
  -Python ..\pyages-runs\venv-tempering\Scripts\python.exe `
  -Campaign ..\pyages-runs\usgs-tempered-full `
  -Source ..\pyages-runs\usgs-prepared-source `
  -Output ..\pyages-runs\usgs-tempered-extension `
  -Workers 8 `
  -PlanSet ess_extension
```

The `launch_usgs_tempered_priority_a.ps1` wrapper fixes `priority_a` and uses
six workers by default. Both launchers require all paths as arguments and write
their PID and log locations to `launcher.json`; they contain no machine-local
paths.

For a complete recalculation, use the global qualified-campaign orchestrator
instead of launching those stages by hand. It first runs or resumes the
ordinary 1,138-case USGS campaign and generates its audit, then runs the common
233-case tempering campaign, applies every registered per-case escalation in
order, skips cases that already pass, and performs the registered warm restart
for `HPAQPAS1-71__L1163` only when necessary. It succeeds only when the complete
705-case posterior cohort meets the 1.10/100/100 gates:

```powershell
.\scripts\qualification\launch_usgs_qualified_campaign.ps1 `
  -Python ..\pyages-runs\venv-tempering\Scripts\python.exe `
  -Source ..\pyages-runs\usgs-prepared-source `
  -RecentMh ..\pyages-runs\usgs-mh-proposals\case_candidate_summary.csv `
  -Output ..\pyages-runs\usgs-qualified `
  -Workers 8 `
  -RunStandard
```

The generated ordinary audit is written to `standard_case_audit.csv`. To reuse
an already audited ordinary campaign, omit `-RunStandard` and pass
`-Audit <case_analysis_complete.csv>` instead. The output also contains
`registered_case_routes.json` with the full escalation parameters for each of
the 235 initially unqualified cases, one subdirectory per numerical rescue
stage, `case_status.csv`, and a terminal `COMPLETE.marker` only after 705/705
qualification. Repeating the same command resumes compatible partial stages.
With an existing audit, add `-PlanOnly` to validate inputs and materialize the
complete workflow without starting numerical work.

The post-processing tools each write a deterministic Markdown analysis beside
the campaign evidence:

- `python -m scripts.qualification.analyze_usgs_tempering_effect --campaign
  <full-campaign>` compares tempered diagnostics with the recorded ordinary-MH
  baseline.
- `python -m scripts.qualification.analyze_usgs_rerun_candidates --campaign
  <full-campaign> --extension <extension>` prioritizes unresolved cases before
  any further computation.
- `python -m scripts.qualification.analyze_usgs_tempered_ess_extension
  --original <full-campaign> --extension <extension>` compares the staged
  extensions with their original results.

These campaign scripts are distinct from the library fallback documented in
`docs/user-guide/mcmc-strategies.md`: the fallback remains disabled unless the
user explicitly sets `tempered_fallback.enabled: true`.

### Complete article reproduction

See the
[article-simulation reference](../docs/reference/article-simulations.md)
for the campaign runners, robustness experiments, post-processing tools, and
audits.

Use an output directory outside the repository:

```powershell
$env:PYTHONNOUSERSITE = "1"
python -m scripts.article.reproduce_article preflight --output ..\pyages-runs\article-1.1 --profile publication-1.1 --identity pretag-candidate --tracerlpm-config validation\tracerlpm\config\runner-config.article.local.yaml --dream-archive external\dream\dream-evidence.zip
python -m scripts.article.reproduce_article run --output ..\pyages-runs\article-1.1 --profile publication-1.1 --identity pretag-candidate --tracerlpm-config validation\tracerlpm\config\runner-config.article.local.yaml --dream-archive external\dream\dream-evidence.zip --workers 6
python -m scripts.article.reproduce_article validate --output ..\pyages-runs\article-1.1 --profile publication-1.1 --identity pretag-candidate
```

The workflow covers the independent forward cases, paired TracerLPM/Excel
robustness campaign, the 1,138-case USGS/TracerLPM groundwater-age database,
shifted-exponential, Holten and Ploemeur campaigns, physical-IG conditioning,
publication package, and hash-validated core archive.
The Holten--Dirichlet prior-sensitivity case is included as a distinct robustness
stage. `resume` reuses validated stages and individual chain/shard
outputs. `validate` checks the fresh campaign manifest, expected stage files,
package hashes, and archive hashes. Canonical runs require a clean Git worktree;
`--allow-dirty` is intended only for development checks.

The canonical preflight also requires the direct versions recorded in
`install/environment.yml`, an installed PyAges version matching the source,
the identity-appropriate source tag when one is required, and a disabled
Python user-site. Keep `PYTHONNOUSERSITE=1` set for direct commands; both
Windows wrappers set it automatically. `--allow-untagged` is development only.
The complete `publication-1.1` profile additionally requires Windows, Excel
desktop 64-bit with Solver, .NET 8, the separately supplied qualified TracerLPM
workbook and XLL, and the frozen DREAM archive. Start from
`validation/tracerlpm/config/runner-config.article.example.yaml`; the preflight
checks all three external files before long-running stages start.

For a machine-to-machine transfer, create a code-free dependency kit and then
bootstrap the matching checkout:

```powershell
.\scripts\windows\prepare_article_transfer.ps1 `
  -DreamArchive <dream-archive> -OutputDirectory <kit-dir> `
  -ZipOutput <kit.zip>
.\scripts\windows\bootstrap_article_machine.ps1 `
  -AssetsPath <kit.zip> -CampaignDirectory <campaign-dir>
```

The kit builder validates all external hashes before copying. The bootstrap
checks repository-contract hashes, creates the pinned Conda environment, loads
the copied assets, runs the functional TracerLPM smoke and stops after the full
preflight; it never starts the long article stages.

The published `1.0` archive uses version DOI `10.5281/zenodo.22150863`. Its
final uploadable bundle can be reproduced from the validated campaign with:

```powershell
python -m scripts.release.build_zenodo_bundle `
  --archive ..\pyages-runs\article-1.0-gmd-archive `
  --output ..\pyages-runs\pyages-1.0-zenodo `
  --zip-output ..\pyages-runs\pyages-1.0-zenodo.zip `
  --tracerlpm-workbook external\tracerlpm\TracerLPM_V_1_0_FourTracers_v17.xlsm `
  --tracerlpm-xll external\tracerlpm\TracerLPMfunctions_64_v_1.xll `
  --doi 10.5281/zenodo.22150863
```

Use `--draft` only for a pre-DOI review bundle. The final CLI refuses to build
without `--doi` and validates both the complete core archive and final ZIP.

`python -m scripts.article.run_case check <case>` has a different purpose: it audits
the optional historical `results/` inventory. Its result must not be used as
the verdict for a fresh campaign.

An existing multi-commit campaign may be promoted without replay only under the
maintainer functional-equivalence procedure documented in
`docs/dev/versioning-citation.md`. Create and validate the separate attestation
with `python -m scripts.release.promote_article_campaign`; historical manifests
must remain unchanged.

- `pyages run`
  Canonical single-date workflow (systematic sampling + calibration) driven by YAML.
- `pyages.workflows.temporal`
  Canonical multi-date Metropolis-Hastings workflow, exposed by the CLI.
- `scripts.qualification.run_system_check`
  Lightweight end-to-end sanity check (LPM generation, tracers, and plotting).
- `scripts.qualification.run_calibration_benchmark`
  Compare Metropolis-Hastings and forward-uncertainty quantification runs.
- `scripts.qualification.benchmark_shifted_exponential_discretization`
  Production-backed benchmark comparing CDF–partial-first-moment convolution,
  adaptive quadrature, and fixed Simpson grids while varying
  shifted-exponential scale and position. It is the main benchmark, writes to
  `results/shifted_exponential_discretization/` by default, and produces a
  reproducible report, CSV evidence, and publication-size figures. For release
  evidence, pass a new external `--output` directory; the runner refuses a
  non-empty target and publishes the completed directory atomically.
  The executable module remains the compatibility facade; its implementation
  is distributed under `scripts/qualification/shifted_discretization/` into
  configuration, numerical primitives, experiment cases, timing and Simpson
  convergence, plotting, reporting, and provenance modules. Its
  [architecture, numerical conventions, configuration fields, table schemas,
  and extension rules](../docs/reference/shifted-discretization.md) are
  documented beside the implementation.
- `scripts.qualification.independent_shifted_exponential_grid`
  Small equation-level cross-check that deliberately imports no PyAges code.
  Its default output remains the retained reviewer-reserve evidence directory;
  use `--output` for an isolated development run.

Windows-only wrappers are grouped under `scripts/windows/`. The core entry
point is `reproduce_article.bat OUTPUT_DIRECTORY`; per-campaign wrappers remain
available for focused diagnostics.

---

## Add a New Data File (choose LPM + tracers)

1) Put your data file under a folder you control (e.g. `examples/my_site/data/`).
   The file must contain columns: `element`, `concentration`, `error`, `unit`, `date`.

2) Choose an LPM model with parameters in `data_core/data_lpm/<model>/params.yaml`.

3) Create a YAML config and run the launcher:

```bash
pyages run examples/my_site/my_config.yaml
```

Minimal YAML:
```yaml
schema_version: 3

workflow:
  kind: single_date

data:
  name: my_site_2010.txt
  year: 2010
  data_dir: examples/my_site/data

lpm:
  models: [exp_shifted]
  directory: data_core/data_lpm
```

4) If the data contains multiple dates, use the temporal workflow:

```bash
pyages run examples/my_site/my_temporal.yaml
```

```yaml
schema_version: 3

data:
  file: examples/my_site/data/ori_my_site_2005_2024.txt
  error_rel: 0.2

lpm:
  models: ["exp_shifted", "ig"]
  directory: data_core/data_lpm

workflow:
  kind: temporal
  mode: span
```

5) Tracer names come from the `element` column. If you need new tracers,
   add them under `data_core/data_tracer/<tracer>/` (see `docs/user-guide/adding-tracer.md`).

---

## Creating New Components

Use the canonical CLI generators:

```bash
pyages new lpm <name> --base scipy
pyages new tracer <name> [--with-decay] [--no-chronicle]
```

Run `pyages new lpm --help` or `pyages new tracer --help` for the complete
options. Complete the scientific definitions in the generated templates, then
validate the installation with `pyages check`.

---

## Expected outputs

- Single-date workflow (`pyages run`)
  - Results under: `<results_root>/test_cases/<dataset_name>/`
  - Core calibration outputs:
    - `parameters_calibration.txt`
    - `results_calibration.txt`
    - `lpm_dist_calibrated.txt`
    - `lpm_histo_calibrated.txt`
    - `lpm_stats_calibrated.txt`
  - Plots/tables from concentration time displays, including:
    - `Metropolis_Hastings/concentration_times.png`
    - `Metropolis_Hastings/concentrations_all_models.txt`
    - equivalent files below `forward_uncertainty_quantification/` when that
      method is enabled
- Temporal workflow (`pyages run` with `workflow.kind: temporal`)
  - Results under:
    `<results_root>/<study_name>/<dataset_stem>/<mode>/<span_full-or-date>/<lpm_type>/`
    (`study_name` defaults to `temporal`)
  - Core outputs:
    - `parameters_calibration.txt`
    - `results_calibration.txt`
    - `lpm_stats_calibrated.txt`
    - `Metropolis_Hastings/concentration_times.png`
    - `Metropolis_Hastings/concentrations_all_models.txt`
    - `Metropolis_Hastings/distributions.txt`
    - `Metropolis_Hastings/distributions_stats.txt`
- `scripts.qualification.run_system_check`
  - Results under: `<results_root>/test/<check_name>/<timestamp>/`
  - Diagnostic plots + console summaries of generated models/tracers.
  - Optional config override: `python -m scripts.qualification.run_system_check --params <file.yaml>`
- `scripts.qualification.run_calibration_benchmark`
  - Results under:
    `<results_root>/test_calib_comp/<timestamp>/prec_<error>/<tracers>/<lpm>/<case>/`
  - Benchmark results comparing MH and FUQ runs (plots + tables).
- `scripts.qualification.benchmark_shifted_exponential_discretization`
  - Results under: `results/shifted_exponential_discretization/` by default.
  - `REPORT.md`, CSV/JSON evidence, a provenance manifest, and PDF/PNG figures.
  - The output directory must be new or empty; use an external campaign path
    for candidate evidence.

## Troubleshooting

- **No figures appear**  
  Ensure the script enables plotting in the params and that your backend is
  available (e.g., run from a local session, not a headless environment).

- **Results are not written where expected**  
  Check the `PYAGES_RESULTS_DIR` environment variable. If unset, results go to
  `<home>/results/PyAges`.

- **`ModuleNotFoundError: pyages`**
  Install the project once with `pip install -e .`, then use `pyages` or
  `python -m ...` entry points.

- **`FileNotFoundError` for data files**  
  Verify the YAML paths and that example datasets are present under
  `examples/<site>/data/`.
