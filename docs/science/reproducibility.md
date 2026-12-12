# Article Reproducibility Layer

The versioned `article/` directory maps manuscript sections to executable
cases without copying the scientific code or distributed inputs. Its
machine-readable registry is `article/cases.yaml`; each case has a manifest
recording its historical inputs, outputs, checksums, environment, and seeds.

## Two evidence layers

The case manifests under `article/` describe the optional historical evidence
inventory. They must remain unchanged because their paths and checksums identify
the older calculations. `scripts.article.run_case check` reports whether that exact
inventory is locally available; it is not the release gate for a fresh run.

The current complete route is the `publication-1.1` profile. It writes every
generated file outside the Git checkout and records resumable stage status.
Its validator is the canonical technical gate for the fresh evidence:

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
python -m scripts.article.reproduce_article status `
  --output $campaign --profile publication-1.1 `
  --identity pretag-candidate
python -m scripts.article.reproduce_article validate `
  --output $campaign --profile publication-1.1 `
  --identity pretag-candidate
```

`pretag-candidate` is for review before the release tag exists and is never
publishable. A tagged candidate uses `release-candidate`; the publishable
route uses `final-release` from the exact annotated `1.1.0` tag. A campaign
directory cannot change profile or identity after its manifest is created.

The preflight checks the direct versions in `install/environment.yml`, the
source and installed PyAges versions, the release identity, versioned inputs,
and the hash-qualified TracerLPM and DREAM dependencies. It also refuses a
Python process whose per-user package directory is enabled, because that
directory can shadow the qualified environment. Development escape hatches
such as `--allow-dirty` and `--allow-untagged` invalidate the publishable
route. While `article/external_evidence.yaml` still marks the final DREAM
archive as pending, the complete-profile preflight must fail before any long
calculation; this is a deliberate release gate.

On Windows,
`scripts\windows\reproduce_article.bat OUTPUT_DIRECTORY [extra arguments]`
sets `PYTHONNOUSERSITE=1` and resumes the selected profile. Resume accepts a
stage only when its successful record and all declared evidence files are
still present.

The stage-to-script map and the rule for creating campaign subdirectories are
documented in {doc}`../reference/article-simulations`. The historical
`core-1.0.2` profile remains available as an immutable compatibility route; it
is not the default current-publication profile.

The `usgs_*` stages are the portable campaign over the USGS/TracerLPM
groundwater-age database. They are distinct from the Excel-driven `tracerlpm`
robustness stage. A historical database campaign has already been executed in
full; routine maintenance should verify source reconstruction, one real forward
smoke case, and the existing publication contract rather than rerun every MCMC
chain. The exact verification ladder and the conditions requiring a fresh full
run are given in {doc}`../reference/article-simulations`.

From the repository root:

```powershell
python -m scripts.article.run_case list
python -m scripts.article.run_case check s3_2_shifted_exponential
python -m scripts.article.run_case postprocess s3_2_shifted_exponential
python -m scripts.article.run_case run s3_2_shifted_exponential
```

- `check` verifies paths and recorded provenance for the optional historical
  inventory without running scientific calculations. A 0/6 result means that
  old evidence is unavailable locally; it says nothing about the status of a
  fresh external campaign.
- `postprocess` requires existing raw outputs and does not create or extend
  MCMC chains.
- `run` is the only action that launches the full calculation. It writes to a
  new timestamped reproduction directory and does not overwrite canonical
  historical results.

The TracerLPM/Excel case requires Windows, Excel, the qualified four-tracer
workbook and the TracerLPM XLL. The preflight verifies their paths and SHA-256
digests. The runner then uses a campaign-local configuration and output tree;
neither the workbook nor generated evidence is written into the repository.

## Manuscript case and output map

This table links each reported analysis to its case identifier and principal
archived output. The commands above provide the common interface; complete
configurations, manifests, checksums, and retained numerical outputs belong to
the immutable publication archive.

| Manuscript result | Case or analysis ID | Main archived output | Historical registry status |
|---|---|---|---|
| Sect. 3 / Appendix A2 | `s3_forward_verification` | 270-case forward-verification results and case-level provenance | `final` |
| Appendix A3 | `shifted_exponential_discretization` | Shift sweep, accuracy envelopes, work counts, timings, figures, and manifest | `final` |
| Appendix A4 | `lpm_integration_regimes` | 41 parameter sets across 12 continuous LPM families, accuracy-matched costs, figures, and manifest | `final` |
| Sect. 3.1 / Appendix B | `s3_1_tracerlpm` | Table 3, paired PyAges--TracerLPM benchmark, and L1/L2 sensitivity results | `partial` |
| Sect. 3.2 / Appendix C | `s3_2_shifted_exponential` | Figure 2, Table 4, posterior samples, and joint-posterior diagnostics | `final` |
| Sect. 4.1 | `s4_1_holten` | Figure 3, posterior age fractions, and diagnostics | `final` |
| Appendix D1 | `holten_prior_dirichlet1` | Prior-only draws, per-well fraction changes, convergence diagnostics, and direct-comparison figure | `complete-sensitivity` |
| Sect. 4.2 / Appendix D2 | `s4_2_ploemeur` | Figure 4, 10/20/30% observational-uncertainty sensitivity, posterior time series, and diagnostics | `final` |

The stabilized core workflow no longer consumes historical result
directories. Its scientific inputs are versioned data/configuration files and
the locally hash-qualified TracerLPM components. Historical outputs may be
compared separately, but are not initial states, priors, gates, or required
files for the new campaign.

### Diagnostic changes require new evidence

Current article runners use
`pyages.calibration.methods.mh.diagnostics` for rank-normalized folded
split-R-hat, bulk ESS, tail ESS, and mean MCSE. Per-chain autocorrelation and
integrated-autocorrelation-time series may still be exported as descriptive
trace aids, but they are not qualification ESS estimates.

Changing a diagnostic formula, its chain-shape handling, or a qualification
gate never authorizes editing a historical manifest or checksum. The
historical layer remains a byte-for-byte control through
`scripts.article.run_case check`. A result reported with the changed diagnostic
belongs to a new campaign directory and a new campaign manifest. If the
diagnostic controls automatic extension, pooling, figure release, or a reported
convergence value, rerun the affected campaign stage before revising the
publication value; recomputing only the final CSV is not equivalent to that
campaign. `reproduce_article resume` therefore refuses a campaign manifest
whose diagnostic contract differs from the current one and directs the caller
to a new `--output` directory.

The legacy single-chain `ess_approx` exported by
`run_remaining_non_ploemeur_simulations.py` is deliberately retained only as a
historical/descriptive length-comparison statistic. It is not used for
multi-chain qualification and must not be presented as the central bulk or
tail ESS.

The dated {doc}`../reports/reproduction_campaign_status_2026-08-27` report
records the current observed state. The historical inventory is available for
0/6 cases in this checkout, while the fresh external campaign validates all
9/9 recorded stages, 87 package artifacts, and 3,046 archived files. This is a
structure-and-checksum result; scientific qualification remains explicit in
each stage output. The archived 270-case forward summary retains its original
`measured_not_yet_qualified` status. The subsequently versioned two-regime
contract qualifies 270/270 cases at the default grid and at the 0.5× and 0.25×
grids; see {doc}`../reports/forward_qualification_2026-08-27`. A clean future
campaign must integrate that verdict instead of rewriting the archived summary.

## What is versioned where

The evidence behind the manuscript must be frozen and version-identifiable,
but large numerical results do not have to be committed to Git. The two layers
have different roles:

- Git tracks source code, configurations, distributed inputs permitted by their
  licences, case manifests, small reference reports, and the exact pointer to
  the scientific archive.
- The immutable scientific archive stores every result needed to recalculate a
  published figure, table, residual, interval, or convergence claim. For MCMC
  cases this includes lossless per-chain retained states (including repeated
  states after rejection), chain identifiers, seeds, initial states, proposal
  settings, acceptance rates, diagnostics, and derived quantities.
- The archive manifest records the archive version or DOI, permanent URL,
  filenames, byte sizes, SHA-256 digests, source commit and tag, environment,
  licences, and the relationship between raw evidence and publication files.

Caches, temporary exports, superseded exploratory runs, and duplicate rendered
files that support no published claim are not required. If raw chains and the
smaller editorial package are deposited separately, the editorial manifest
must identify every archive part by immutable URL, size, and SHA-256. A mutable
cloud folder or an unversioned local `results/` directory is not an archive.

For `holten_prior_dirichlet1`, the historical `check` currently reports missing
chains, pilots, and historical manifest plus a runner checksum mismatch. Unit
tests can qualify the Jacobian implementation, but they cannot validate the
manuscript's reported posterior-sensitivity result. The campaign has reportedly
been run elsewhere, so the next action is evidence integration and independent review,
not an automatic duplicate calculation.

The hash-valid core archive is now preserved as an immutable external deposit
on Zenodo under version DOI
[`10.5281/zenodo.22150863`](https://doi.org/10.5281/zenodo.22150863). It freezes
the in-scope inputs, machine-readable results, figures, tables, environment,
per-stage source revisions, and provenance metadata for release `1.0`. The
local archive, Git revisions, and case manifests remain the working
traceability layer.

## Final Zenodo bundle

The complete campaign ends with the core archive
`../pyages-runs/article-v1-gmd-archive`. The published reader bundle was built
with its reserved version DOI, without rerunning simulations:

```powershell
python -m scripts.release.build_zenodo_bundle `
  --archive ..\pyages-runs\article-v1-gmd-archive `
  --output ..\pyages-runs\pyages-1.0-zenodo `
  --zip-output ..\pyages-runs\pyages-1.0-zenodo.zip `
  --tracerlpm-workbook external\tracerlpm\TracerLPM_V_1_0_FourTracers_v17.xlsm `
  --tracerlpm-xll external\tracerlpm\TracerLPMfunctions_64_v_1.xll `
  --doi 10.5281/zenodo.22150863
```

Add `--article-doi` when the GMD article or preprint DOI is known. For a local
metadata review of a future archive before DOI reservation, use `--draft`;
the final command refuses a missing DOI. Validate the directory and ZIP
together with:

```powershell
python -m scripts.release.build_zenodo_bundle `
  --validate-only ..\pyages-runs\pyages-1.0-zenodo `
  --zip-output ..\pyages-runs\pyages-1.0-zenodo.zip
```

The source tree, tag `1.0`, its commit, the validated archive, and the Zenodo
record form the released `1.0` identity. The full identity and DOI rules are
maintained in
{doc}`../dev/versioning-citation`.
