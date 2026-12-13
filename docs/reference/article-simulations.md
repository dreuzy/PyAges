# Article simulation map

The article workflow is organized around reproducible scientific campaigns,
not around the implementation classes in `pyages`. This page identifies the
stable entry points, the hydrological question attached to each calculation,
and the rule used to decide when a campaign needs its own subdirectory.

## Directory rule

The current layout is intentional:

```text
scripts/article/
├── reproduce_article.py       complete, profiled campaign
├── run_case.py                historical case registry
├── run_full.py                one focused manuscript case
├── run_*.py                   stable single-file case runners
├── postprocess_*.py           derived products from completed runs
├── audit_*.py and build_*.py  checks and publication products
└── usgs/                      multi-module campaign with its own lifecycle
```

A script remains at the root when it is a stable command or a self-contained
case runner. A subdirectory is justified when a campaign has several
cooperating modules, its own prepare/run/assemble/validate lifecycle, or its
own machine-readable contracts. `usgs/` meets those criteria; the individual
Holten, Ploemeur, and shifted-exponential runners do not currently need one
directory each.

This avoids two problems: breaking module paths already recorded in manifests
and tests, and separating a scientific case from the post-processing that
interprets it. If a root runner later grows into several modules, its existing
module path must remain as a compatibility entry point.

## Stable entry points

| Command | Use | What it does not establish |
| --- | --- | --- |
| `python -m scripts.article.reproduce_article` | Complete campaign selected from `article/reproduction_profiles.yaml` | Scientific acceptance beyond the qualification rules of each stage |
| `python -m scripts.article.run_full` | Fresh, focused rerun of one manuscript case | A complete publication archive |
| `python -m scripts.article.run_case` | List cases and inspect the optional historical inventory | Validity of a newly calculated campaign |
| `python -m scripts.article.usgs` | Portable USGS prepare/run/assemble/validate lifecycle | Validation of evidence outside the selected USGS contract |

`preflight`, `run`, `resume`, `status`, and `validate` are distinct operations.
In particular, `validate` checks the campaign records and expected artifacts;
it does not replace hydrological interpretation or convergence review.

## Scientific campaign map

| Campaign or stage family | Principal module | Hydrological purpose |
| --- | --- | --- |
| `forward`, `tracerlpm_smoke`, `tracerlpm` | `validation.tracerlpm.benchmark.scripts.compare_pyages`, `smoke_tracerlpm_runtime.py`, `run_tracerlpm_article_campaign.py` | Compare tracer convolution results, exercise the qualified four-tracer Excel/XLL path on one official workbook sample, then run the complete TracerLPM campaign |
| `objective_*` | TracerLPM benchmark modules under `validation/` | Test whether L1 or L2 objective choice changes the inferred groundwater-age solution |
| `shifted_exponential`, `shifted_geometry`, `shifted_discretization` | `run_final_shifted_exponential.py` and `postprocess_shifted_exponential_*.py` | Recover mean transit time and the young-water delay, then test posterior geometry and time discretization |
| `holten_h4`, `holten_prior` | `run_final_holten_h4.py`, `run_holten_prior_robustness.py` | Infer four age fractions from complementary tracers and quantify sensitivity to the compositional prior |
| `ploemeur_shifted`, `ploemeur_ig`, `ploemeur_uncertainty` | `run_ploemeur_*.py` | Compare transit-time models and observational-error assumptions for the Ploemeur wells |
| `usgs_*` | `scripts.article.usgs` | Reconstruct and run the USGS/TracerLPM groundwater-age database through a portable, contract-based workflow |
| `usgs_article_validate` | `scripts.article.usgs.validate_article_evidence` | Validate the checked-in 900-case catalogue and the 705/705 qualified posterior evidence used by the article without replaying historical recovery trees |
| `dream_validate` | `scripts.release.validate_external_evidence` | Verify the identity and checksum of the separately produced DREAM comparison |
| `package`, `archive` | release builders under `scripts/release/` | Freeze the traceable editorial package and scientific archive |

The exact stage order belongs to the selected profile, not to this table. The
current publication profile is `publication-1.1`; `core-1.0.2` remains an
immutable compatibility profile.

## USGS/TracerLPM database campaign

This is the database campaign under `scripts/article/usgs/`, not the separate
PyAges--TracerLPM robustness benchmark run through Excel. Its immutable inputs
are the USGS national groundwater-age archive and the TracerLPM 1.1 workbook.
They have different roles and must not be cited as if they were one source:

- **Database used as input:** Jurgens, B. C., Musgrove, M., McAdoo, M. A.,
  McMahon, P. B., and Faulkner, K. E. (2022), *Data for Distribution of
  Groundwater Age in Aquifers Used for Public Supply in the Continental United
  States, 2004–2017 (Version 1.1: June 2022)*, USGS data release,
  [doi:10.5066/P9W7T0DN](https://doi.org/10.5066/P9W7T0DN). PyAges reads the
  frozen Tables 1–10 from this release; Table 4 is the main campaign input.
- **Scientific interpretation of the national database:** Jurgens, B. C.,
  Faulkner, K. E., McMahon, P. B., Hunt, A. G., Casile, G. C., Young, M. B.,
  and Belitz, K. (2022), “Over a third of groundwater in USA public-supply
  aquifers is Anthropocene-age and susceptible to surface contamination,”
  *Communications Earth & Environment*, 3, 153,
  [doi:10.1038/s43247-022-00473-y](https://doi.org/10.1038/s43247-022-00473-y).
  This article provides the scientific context; it is not the input archive.
- **Software, model equations and workbook conventions:** Jurgens, B. C.,
  Böhlke, J. K., and Eberts, S. M. (2012), *TracerLPM (Version 1): An Excel
  workbook for interpreting groundwater age distributions from environmental
  tracer data*, USGS Techniques and Methods 4-F3,
  [doi:10.3133/tm4F3](https://doi.org/10.3133/tm4F3). The frozen version 1.1
  workbook supplies tracer histories and definitions, not a second set of
  field observations.

The preparation and article-evidence populations are related as follows:

| Step | Cases | Meaning |
| --- | ---: | --- |
| USGS Table 4 source rows | 1,282 | Immutable rows in the Jurgens et al. data release |
| Cases after multi-date grouping | 1,279 | Rows marked `Multiple dates and tracers` are grouped by sample identifier |
| Prepared campaign cases | 1,138 | 141 BMM/helium-4 cases with unresolved archived semantics remain excluded |
| Individually evaluable targets | 900 | Complete deterministic L1 and chi-square comparison |
| Unavailable individual targets | 238 | Preserved in the exclusion ledger, not silently dropped |
| Standard posterior / historical compatibility | 705 / 195 | Separate evidence cohorts within the 900 evaluable targets |

Preparation also deduplicates 164 tracer histories. These counts describe
PyAges transformations of the cited USGS release; they are not sample counts
reported directly by the associated journal article.

The separate `run_legacy_compatibility_mcmc.py` extension reruns 195 corrected
historical-compatibility cases. It is an audit campaign, not one of the four
stable portable `usgs_*` stages. The `publication-1.1` profile instead runs
`usgs_article_validate`, which checks the frozen article catalogue: 900
deterministic cases, 705 standard posterior cases, 705 qualified and zero
unqualified. It records file hashes and source selection in a compact contract.
This verifies the historical article evidence but does not claim to regenerate
its external recovery trees; a new computer reruns the separate portable
1,138-case campaign.

A new complete MCMC calculation is not needed merely to check that the
programmed route still exists. Use three levels of evidence:

1. Run the focused tests, including the opt-in full preparation golden.
2. Prepare a new external campaign with `--skip-forward-validation`, run one
   real forward smoke case, and validate it at level `prepared`.
3. Validate an existing completed campaign at level `publication` when its
   raw results are available.

Only level 3 proves that all 1,138 terminal case records and their retained
chains are present. A full rerun is warranted when a source hash, scientific
model, convolution convention, MCMC protocol, or release evidence identity
changes. Documentation and orchestration-only changes require levels 1 and 2,
not another multi-day sampling campaign. If no level-3 raw campaign exists for
the exact release commit, perform one complete run after the code is frozen,
rather than several complete runs during development.

```powershell
$env:PYTHONNOUSERSITE = "1"
python -m pytest -q tests/scripts/article/usgs
python -m pytest -q --run-extensive `
  tests/scripts/article/usgs/test_sources_and_prepare.py

$check = "C:\pyages-runs\usgs-program-check"
python -m scripts.article.usgs prepare `
  --campaign $check --skip-forward-validation
python -m scripts.article.usgs run `
  --campaign $check --max-cases 1 --smoke
python -m scripts.article.usgs validate `
  --campaign $check --level prepared
```

Use a new `$check` directory for every preparation: `prepare` deliberately
refuses to reuse an existing campaign root. Run these checks in the qualified
article environment. If disabling the Python user site makes a dependency
unavailable, the active interpreter is not qualified for release evidence.

## Reproducible execution

Run the complete profile from the repository root and write numerical results
outside the Git checkout:

```powershell
$env:PYTHONNOUSERSITE = "1"
$campaign = "C:\pyages-runs\article-1.1"
$tracer = "validation\tracerlpm\config\runner-config.article.local.yaml"
$dream = "external\dream\dream-evidence.zip"

python -m scripts.article.reproduce_article preflight `
  --output $campaign --profile publication-1.1 `
  --identity pretag-candidate --tracerlpm-config $tracer `
  --dream-archive $dream
python -m scripts.article.reproduce_article run `
  --output $campaign --profile publication-1.1 `
  --identity pretag-candidate --tracerlpm-config $tracer `
  --dream-archive $dream --workers 6
python -m scripts.article.reproduce_article validate `
  --output $campaign --profile publication-1.1 `
  --identity pretag-candidate
```

Use `resume` in place of `run` after an interrupted calculation. A campaign
cannot be resumed under a different profile or release identity. The complete
profile also requires the qualified external TracerLPM configuration and DREAM
archive; the preflight stops before long calculations if either dependency is
not hash-qualified.

See {doc}`../science/reproducibility` for the evidence model and release
identity rules, and the repository
[`scripts/article/README.md`](path:../../scripts/article/README.md)
for the concise maintainer-facing map.
