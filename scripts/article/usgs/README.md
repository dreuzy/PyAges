# Portable USGS campaign

This package reconstructs the USGS/TracerLPM population used by the article
from the two immutable sources tracked under `data_core/sources/usgs/`. It does
not use any previous external run tree and does not execute workbook macros.

## Interface

Run all commands from a checkout containing the same PyAGES version as the
release candidate:

```console
python -m scripts.article.usgs prepare --campaign D:/campaigns/usgs-1.1-rc1
python -m scripts.article.usgs run --campaign D:/campaigns/usgs-1.1-rc1 --workers 12
python -m scripts.article.usgs assemble --campaign D:/campaigns/usgs-1.1-rc1
python -m scripts.article.usgs validate --campaign D:/campaigns/usgs-1.1-rc1 --level publication
```

`prepare` refuses an existing campaign directory. It verifies both source
SHA-256 values, extracts the ten USGS tables byte-for-byte, reconstructs the
population, builds the UZ overlay and validates the prepared contract. The
deterministic population is 1,282 source rows, 1,279 grouped cases, 1,138
included cases, 141 documented exclusions and 164 unique histories. The UZ
overlay contains 116 cases and 332 modified observations; active treatments
are `-99` and `by uz parm`, treatment `0` is inactive, and the final grid phase
offset is +0.25 year.

For a quick preparation test, `--skip-forward-validation` omits the 348 UZ
forward evaluations. Such a campaign passes `--level prepared`, but cannot pass
`--level publication`.

`run` is resumable: existing terminal result files and explicit failure files
are not recomputed. It uses six excluded 1,500-step pilot chains and six
5,000-step production chains per case. The production draws use burn-in 0.20,
thinning 5, a relative-L1/Laplace target and deterministic seeds and starts.
No previous deterministic optimum is used.

Independent machines can select disjoint stable shards:

```console
python -m scripts.article.usgs run --campaign D:/campaigns/usgs-shard-1 --shard 1/4
python -m scripts.article.usgs run --campaign D:/campaigns/usgs-shard-2 --shard 2/4
```

Each machine starts from an identical prepared campaign. Copy the completed
campaign roots next to the assembly machine, then repeat `--results`:

```console
python -m scripts.article.usgs assemble --campaign D:/campaigns/usgs-assembled --results E:/transfer/usgs-shard-1 --results E:/transfer/usgs-shard-2
```

Assembly accepts identical duplicates and refuses divergent duplicates. It
does not infer scientific completeness; `validate --level completed` or
`--level publication` performs that check.

## Contracts and portability

The four semantic manifests are:

- `prepared_inputs_manifest.json`
- `run_contract.json`
- `assembled/assembly_contract.json`
- `validation/validation_contract.json`

Volatile machine, time, branch and executable information is kept separately
in `execution_metadata.json`, `run_execution.json`,
`assembled/assembly_execution.json` and
`validation/validation_execution.json`. Scientific input and result references
are relative to the campaign root. A prepared campaign may therefore be copied
to another computer without rewriting JSON or CSV files.

The historical reference run had 1,138 direct successes, 1,137 MCMC successes,
one preserved MCMC failure (`CVALPAS1-05__L1085`) and 13,644 completed pilot and
production chains. A new fully successful run (1,138 MCMC successes) is also a
valid completed campaign.
