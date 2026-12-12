# Article simulation scripts

This directory contains the execution layer for the PyAges manuscript.  The
scientific models remain in `pyages/`, the observations in the example and
site directories, and the publication protocol in `article/`.  These scripts
assemble those pieces into traceable calculations and derived figures.

## Where to start

- `reproduce_article.py` is the canonical entry point for a complete campaign.
  It checks the source, environment and external evidence before running the
  stages declared in `article/reproduction_profiles.yaml`.
- `run_full.py` starts one focused manuscript case in a fresh external output
  directory.
- `run_case.py` exposes the case registry and audits historical results.  Its
  `check` action does not validate a newly calculated campaign.

Run modules from the repository root, for example:

```powershell
python -m scripts.article.reproduce_article --help
python -m scripts.article.run_full --help
```

One-off audit and post-processing commands require their external evidence to
be named explicitly. For example, pass `--article` to
`audit_ploemeur_article_nonregression`. Shifted-exponential geometry defaults
to `$PYAGES_RUNS_DIR/article-1.0.2/shifted_exponential`; when the environment
variable is unset, it uses `~/pyages-runs`.

The same map is published in the
[article-simulation reference](../../docs/reference/article-simulations.md),
with the campaign stages and their hydrological roles.

## Directory rule

Keep stable command modules and self-contained case runners at this directory
root.  Create a subdirectory only when one campaign needs several cooperating
modules, its own lifecycle, or machine-readable contracts; `usgs/` is the
current example.  Do not split Holten, Ploemeur or shifted-exponential scripts
into directories merely by model name.  Their existing module paths are
recorded in tests and reproduction manifests and therefore form part of the
compatibility contract.

If a root runner later needs a package, retain the old module as a thin command
wrapper so that published invocations continue to work.

## Script map

| Group | Main scripts | Scientific role |
| --- | --- | --- |
| Full orchestration | `reproduce_article.py`, `smoke_tracerlpm_runtime.py`, `run_full.py`, `run_case.py` | Preflight, exercise Excel/XLL, execute, resume and validate publication campaigns |
| Synthetic shifted exponential | `run_final_shifted_exponential.py` | Recover known mean-age scale and piston-flow delay from synthetic tracer concentrations |
| Holten aquifer | `run_final_holten_h4.py` | Infer four groundwater age fractions from ³H, tritiogenic ³He, ⁸⁵Kr and ³⁹Ar |
| Ploemeur aquifer | `run_ploemeur_shifted_exponential_final.py` | Compare full-record and 2014–2015 CFC calibrations for wells F09 and F11 |
| Robustness | `run_holten_prior_robustness.py`, `run_ploemeur_uncertainty_sensitivity.py`, `run_ploemeur_targeted_ig_reproduction.py` | Test sensitivity to priors, observation errors and transit-time model choice |
| Derived products | `postprocess_*.py`, `build_*.py`, `update_manuscript_figures.py` | Read completed calculations; create tables, figures, reports or manuscript assets |
| Scientific audits | `audit_*.py`, `campaign_comparison.py`, `verify_forward.py` | Compare evidence without launching the main MCMC campaigns |
| USGS/TracerLPM database | `usgs/` | Reconstruct and run the portable 1,138-case campaign; validate the frozen 900/705 article evidence separately |

Names containing `final` identify the protocol retained for the manuscript;
they do not mean that newer exploratory scripts should overwrite their output.

## Common phase vocabulary

The main simulation runners use the same progression:

1. `prepare` normalizes observations and records their provenance when needed.
2. `pilot` estimates an MCMC proposal covariance; pilot draws are not part of
   the reported posterior.
3. `production` runs independent, deterministically seeded chains.
4. `analyze` checks convergence, may extend only failing cases, and writes
   posterior summaries, tracer predictions and publication figures.

Existing chain files are reused by several runners.  Do not mix outputs from
different commits or numerical settings in one directory.

## Reproducibility contract

- For a complete campaign, use an output directory outside the Git repository
  and run `preflight` before the long calculations.
- Keep `PYTHONNOUSERSITE=1`; the preflight verifies the pinned article
  environment and rejects an unqualified user-site package overlay.
- Canonical runs require a clean, correctly tagged source tree.  Development
  escape hatches such as `--allow-dirty` are recorded and are not publishable.
- Seeds, numerical settings, source/input hashes and artifact hashes are stored
  in campaign manifests.  `resume` skips only stages whose declared products
  are still present.
- `tracerlpm_smoke` must succeed before the long Excel stage; the checked-in
  USGS catalogue must pass `usgs_article_validate` with 900 deterministic and
  705/705 qualified posterior cases.
- The complete profile also needs the separately supplied TracerLPM/Excel and
  DREAM evidence described in [`article/README.md`](../../article/README.md).
