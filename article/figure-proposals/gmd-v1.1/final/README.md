# Final GMD figure builder

This bundle and `scripts/article/build_gmd_figures.py` are the maintained,
standalone entry point for the two selected GMD figures. The builder does not
import any `revision-*` script or the earlier proposal builder.

## Build

From the repository root:

```powershell
python scripts/article/build_gmd_figures.py
```

The tested release environment is Python 3.12.4. Exact plotting-library
versions are recorded in `requirements.txt`; the manifest also records the
versions used for every build. To reproduce that environment in a fresh
virtual environment:

```powershell
python -m pip install -r article/figure-proposals/gmd-v1.1/final/requirements.txt
```

The command regenerates both figures, their captions, a source/output manifest,
and a non-regression report. It reads numerical results only; it does not run a
forward model, optimizer, simulation, or MCMC sampler. The retained numerical
inputs are copied under `data/sources/`, so the default build no longer depends
on absolute paths under `C:\pyages-runs`.

## Updating the result sources

Edit `figure_sources.json`, or pass another configuration file:

```powershell
python scripts/article/build_gmd_figures.py `
  --sources C:\path\to\updated_figure_sources.json
```

Each USGS entry needs one saved objective grid, its metadata file, and a glob
that resolves to the retained cold-chain files. The B1 entry points to the
paired-results CSV. Paths may be absolute or relative to the configuration
file. Keep the portable defaults unless a new scientific campaign is selected;
in that case, rebuild once with the external paths and then refresh the staged
inputs and their manifest together.

## Outputs

`outputs/` contains exactly two figures, each in two forms:

- `figure_usgs_objective_mcmc.pdf` and `.png`;
- `figure_b1_l1_l2.pdf` and `.png`.

The PDF is the submission-quality vector version. The PNG is a 600 dpi,
non-lossy fallback and preview. Both composite figures are already assembled
into one file per figure.

## Automated checks

The builder checks that:

- all required result columns and files exist;
- six cold chains are available for each USGS case;
- input hashes are unchanged by the build;
- PDFs are below 2 MiB and PNGs below 5 MiB;
- PNGs carry approximately 600 dpi metadata;
- figure widths exceed 80 mm;
- the PDF/PNG output set is complete.

The PDF and PNG writers omit volatile metadata. With unchanged inputs and the
pinned plotting stack, consecutive builds are therefore byte-identical.

Poppler is used separately during release review to confirm embedded fonts,
vector-only PDF content, physical dimensions, and visual rendering.

The format choices follow the current Copernicus figure guidance:
https://publications.copernicus.org/for_authors/manuscript_preparation.html

Historical `revision-*` directories remain as an audit trail, but they are not
dependencies of this builder.

## Current B1 numerical source

The final B1 snapshot comes from the completed RC2 paired objective campaign:

`C:\pyages-runs\article-publication-1.1-1.1.0rc2-20261209\reviewer\objective\paired\results-paired.csv`

The portable copy is stored at `data/sources/b1/results-paired.csv`. Its
expected SHA-256 is
`66e211165abd2c758d2a5c520d1946fcfbaab742224914ad3cad1c7caf732f55`.
The builder records the MTT comparison counts and optimizer statuses in
`data/figure_manifest.json`; it does not rerun either objective branch.
