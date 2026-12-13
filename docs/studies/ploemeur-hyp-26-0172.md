# Ploemeur long-term CFC campaign (HYP-26-0172)

This page is the operational route for the CFC time-series study associated
with the resubmitted HYP-26-0172 manuscript. The implementation is deliberately
confined to `sites/ploemeur/studies/HYP-26-0172`; generated calculations remain
under the Git-ignored `results/HYP-26-0172` root.

## Choose the intended target

The repository exposes two targets and does not treat them as interchangeable.

| Target | Question | Entry point | Default output |
| --- | --- | --- | --- |
| Current ten-experiment matrix | Does the maintained study run with the current physical-parameter workflows? | `scripts.run_all` | `results/HYP-26-0172` |
| Article-compatible F09/F11 campaign | Does a fresh calculation remain close to the resubmitted article? | `scripts.run_article_compat` | `results/HYP-26-0172/article_compat` |

The distinction matters for the shifted inverse Gaussian. The current matrix
uses the maintained physical-parameter target. The article-compatible runner
preserves the article's uniform SciPy `(shape, scale, shift)` prior after its
exact conversion to physical `(M, S, t0)` coordinates. The transformed density
is proportional to `2/S` on a curved support. Running the current matrix alone
therefore does not establish inverse-Gaussian reproduction of the article.

## Install and inspect without calculating

Use Python 3.12--3.14 from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade -r install/bootstrap-constraints.txt
python -m pip install -c install/constraints.txt -e ".[dev,docs]"
python -m pip check
```

Validate the ten matrix rows and print the article-compatible plan. Neither
command starts an MCMC calculation:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.validate_study
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_article_compat
```

The first command must report ten validated, enabled experiments. The plan
must list the shifted-exponential run, the gated inverse-Gaussian run, and the
final proximity validator.

## Short end-to-end software qualification

Exercise the same matrix-managed execution, extraction, figure-building, and
TIFF-validation route with short chains:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_all `
  --profile smoke --max-workers 1
```

The smoke profile keeps four independent chains but uses only 100 tuning and
100 production transitions. It tests the software path; its posterior values
and convergence diagnostics are not scientific evidence.

To restart an interrupted smoke run without mixing it with production:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_all `
  --profile smoke --max-workers 1 --resume
```

## Article-compatible calculation

Start a fresh calculation only with an empty output root:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_article_compat `
  --phase all --workers 2
```

The orchestrator runs:

1. four five-chain shifted-exponential calibrations for F09/F11, using the
   complete record and the independent 2014--2015 window;
2. six gated inverse-Gaussian ensembles for F09/F11: full series,
   2012--2024 conditioned on the full series, and 2014--2015 conditioned on the
   preceding posterior;
3. compact non-regression validation against values transcribed from the
   resubmitted article and its versioned audits.

The inverse-Gaussian stage may automatically extend a non-converged full-series
case. If an interrupted IG campaign already has the shifted-exponential
summary, continue it with:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_article_compat `
  --phase resume --workers 2
```

Rerun only the comparison after inspecting or restoring completed summaries:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_article_compat `
  --phase validate
```

## Meaning of a proximity PASS

`expected/reference_metrics.yaml` is the authoritative comparison contract.
It records sources, values, and a stochastic age tolerance of the larger of
2 years or 5% of the reference value. The validator checks:

- exactly four shifted-exponential and six inverse-Gaussian summary rows;
- split-Rhat below 1.01 and bulk/tail ESS of at least 300;
- the four shifted-exponential medians and 10--90% intervals;
- the key inverse-Gaussian F09/F11 medians available in the article evidence;
- PDF, CDF, median-age, and CFC equivalence after IG coordinate conversion;
- the three scientific orderings explicitly retained in the article.

A `PASS` means a new stochastic calculation is close under this declared
contract. It is not bit-for-bit identity, proof that independent and
conditioned windows are equivalent, or independent validation of the chosen
hydrogeological model.

The durable compact outputs are:

```text
results/HYP-26-0172/article_compat/validation/
|-- proximity_checks.csv
|-- proximity_summary.json
|-- proximity_report.md
`-- validation_manifest.json
```

The validation manifest hashes the reference file and all three consumed CSV
summaries. Archive it together with both calculation manifests.

## Current ten-experiment production matrix

After the smoke and targeted article-compatible campaign are satisfactory, run
the complete maintained study:

```powershell
python -m sites.ploemeur.studies.HYP-26-0172.scripts.run_all `
  --max-workers 2
```

The matrix covers the F09/F11 main calculations, the F38/MF1/PE pre-/post-2012
analysis, observation-error sensitivity, F11 initialization sensitivity, and
CFC-11-only sensitivity. It builds the declared derived CSV tables and Figures
3--6/A1, then validates the submission TIFF files.

## Isolation and cleanup

Source files stay below the study directory, with focused tests below
`tests/ploemeur`. Read the Docs needs only this page and one navigation entry.
No generated result is imported into `pyages`, and `results/` is ignored by
Git.

Removing a generated campaign never requires editing source files. Delete only
the exact named profile below `results/HYP-26-0172` after archiving its
manifests and compact validation products. Never use a broad repository-root
cleanup command for this purpose.

For the complete experiment-to-figure and output contracts, see the
[`HYP-26-0172 study README`](https://github.com/dreuzy/PyAges/blob/main/sites/ploemeur/studies/HYP-26-0172/README.md).
