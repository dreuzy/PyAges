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

`run_legacy_compatibility_mcmc.py` is a separate audit extension for 195
corrected historical-compatibility cases. It is not exposed by the stable
`python -m scripts.article.usgs` interface and is not a stage of
the portable lifecycle. `publication-1.1` validates its frozen article output
with `usgs_article_validate`; it does not replay the external recovery trees.

## Consolidated deterministic comparison

The article-level deterministic comparison combines the 705 directly
replayable cases with the 195 cases replayed under explicit historical
TracerLPM compatibility conventions. Once both source analyses exist, build
the auditable 900-case tables, figures and report with:

```console
python -m scripts.article.usgs.summarize_direct_900 AUDIT_ROOT OUTPUT_DIRECTORY REPORT.md
```

`AUDIT_ROOT` must contain the direct analysis tables and root-cause
classification. By default, the command selects the newest completed
`deterministic_legacy_compatibility_195_optimized_*` directory below that
root; use `--legacy-run` to pin a specific run. The command refuses incomplete
or duplicate populations instead of publishing a partial comparison.

## Verification without another complete rerun

The historical reference campaign has already been calculated in full.
Repeating all MCMC chains is useful only after a scientific input or protocol
change, or when a new release must carry fresh evidence from its exact tagged
source. A documentation, packaging, or orchestration change should instead use
this verification ladder:

Run every level from the qualified article environment with
`PYTHONNOUSERSITE=1`. If that setting makes NumPy or another pinned dependency
unavailable, the active interpreter is not suitable for release evidence.

1. Check the command contracts and source hashes:

   ```console
   python -m pytest -q tests/scripts/article/usgs tests/scripts/article/test_article_campaign.py
   ```

2. Reconstruct the complete 1,138-case input population and its UZ overlay:

   ```console
   python -m pytest -q --run-extensive tests/scripts/article/usgs/test_sources_and_prepare.py
   ```

3. Exercise the installed command path on a new external directory without
   launching the complete MCMC workload:

   ```console
   python -m scripts.article.usgs prepare --campaign D:/campaigns/usgs-program-check --skip-forward-validation
   python -m scripts.article.usgs run --campaign D:/campaigns/usgs-program-check --max-cases 1 --smoke
   python -m scripts.article.usgs validate --campaign D:/campaigns/usgs-program-check --level prepared
   ```

The smoke run constructs a real PyAges problem from the frozen database,
checks the six deterministic starting points and evaluates the published
coordinates. It does not claim MCMC completion. When a previous raw campaign
is available, the stronger non-recomputing check is:

```console
python -m scripts.article.usgs validate --campaign D:/campaigns/usgs-complete --level publication
```

That final validator requires all 1,138 direct terminal results, all 1,138
MCMC terminal records, the retained chains and the UZ forward validation. If
no such raw campaign exists for the exact release commit, run the complete
campaign once after code freeze; repeated full development runs add cost but
do not strengthen the release identity.

## Reader-facing evidence summary

The article's 900-case deterministic comparison and staged 705-case posterior
analysis can be materialized as a concise Read the Docs section. The generator
writes nine reader-facing pages, including a case-study landing page and one
worked-example page per parameter-space dimension. The 19 examples comprise
five 1D profiles, ten 2D surfaces and four sets of conditional 3D slices plus
perspective parameter-space and objective-surface views. A
compact CSV table, a complete JSON Lines record and source hashes preserve the
full population-level evidence. The generator removes the obsolete
page-per-case output on regeneration. Raw chains remain in the versioned Zenodo
reproduction archive.

The tempered root must contain the registered representative figures under
`objective_profiles_showcase_1d`, `objective_surfaces_full_2d`,
`objective_surfaces_failed_examples_2d`, `objective_surfaces_showcase_2d` and
`objective_slices_showcase_3d`. Missing figures fail generation rather than
silently shrinking the documented selection. The 3D figures are three pairwise
conditional cuts: two parameters vary while the third is fixed at the direct
L1 optimum. The accompanying 3D view combines the retained-draw cloud with
perspective renderings of those cuts. A compact JSON payload drives a
dependency-free, high-DPI canvas on Read the Docs: it rotates automatically,
offers one full-width scene at a time and supports pointer, touch and keyboard
inspection. The static plate remains the print and no-JavaScript fallback.
Both representations are explicitly presented as cuts, not marginalizations
or a complete four-dimensional objective rendering.

The 1D and 3D figures can be reconstructed from the exact objective and final
selected chain sets with:

```console
python -m scripts.qualification.reconstruct_usgs_dimension_examples \
  --dimension 1 \
  --catalog-jsonl docs/studies/usgs-tracerlpm/data/case_catalog.jsonl \
  --mcmc-audit-csv /path/to/audit/case_analysis_complete.csv \
  --tempered-root /path/to/usgs_tempered_full_233 \
  --ess-root /path/to/usgs_tempered_ess_extension \
  --priority-root /path/to/usgs_tempered_priority_a_16 \
  --recovery-root /path/to/usgs_tempered_recovery_likely_19 \
  --recovery-root /path/to/usgs_tempered_recovery_pilot_23 \
  --recovery-root /path/to/usgs_tempered_recovery_accessible_7 \
  --recovery-root /path/to/usgs_tempered_recovery_promoted_7 \
  --recovery-root /path/to/usgs_tempered_recovery_hard_remaining \
  --recovery-root /path/to/usgs_tempered_hpaqp71_warm_extension \
  --source /path/to/prepared_usgs_campaign \
  --output /path/to/usgs_tempered_full_233/objective_profiles_showcase_1d

python -m scripts.qualification.reconstruct_usgs_dimension_examples \
  --dimension 3 \
  --catalog-jsonl docs/studies/usgs-tracerlpm/data/case_catalog.jsonl \
  --mcmc-audit-csv /path/to/audit/case_analysis_complete.csv \
  --tempered-root /path/to/usgs_tempered_full_233 \
  --ess-root /path/to/usgs_tempered_ess_extension \
  --priority-root /path/to/usgs_tempered_priority_a_16 \
  --recovery-root /path/to/usgs_tempered_recovery_likely_19 \
  --recovery-root /path/to/usgs_tempered_recovery_pilot_23 \
  --recovery-root /path/to/usgs_tempered_recovery_accessible_7 \
  --recovery-root /path/to/usgs_tempered_recovery_promoted_7 \
  --recovery-root /path/to/usgs_tempered_recovery_hard_remaining \
  --recovery-root /path/to/usgs_tempered_hpaqp71_warm_extension \
  --source /path/to/prepared_usgs_campaign \
  --output /path/to/usgs_tempered_full_233/objective_slices_showcase_3d
```

When the 81 x 81 slice archives and static figures already exist, regenerate
only the lightweight browser payloads without rebuilding the objective grids:

```console
python -m scripts.qualification.reconstruct_usgs_dimension_examples \
  --dimension 3 \
  --interactive-only \
  --catalog-jsonl docs/studies/usgs-tracerlpm/data/case_catalog.jsonl \
  --mcmc-audit-csv /path/to/audit/case_analysis_complete.csv \
  --tempered-root /path/to/usgs_tempered_full_233 \
  --ess-root /path/to/usgs_tempered_ess_extension \
  --priority-root /path/to/usgs_tempered_priority_a_16 \
  --recovery-root /path/to/usgs_tempered_recovery_likely_19 \
  --recovery-root /path/to/usgs_tempered_recovery_pilot_23 \
  --recovery-root /path/to/usgs_tempered_recovery_accessible_7 \
  --recovery-root /path/to/usgs_tempered_recovery_promoted_7 \
  --recovery-root /path/to/usgs_tempered_recovery_hard_remaining \
  --recovery-root /path/to/usgs_tempered_hpaqp71_warm_extension \
  --source /path/to/prepared_usgs_campaign \
  --output /path/to/usgs_tempered_full_233/objective_slices_showcase_3d
```

```console
python -m scripts.article.usgs.build_case_catalog \
  --direct-csv /path/to/analysis_directe_complete_900/case_analysis_900.csv \
  --mcmc-audit-csv /path/to/audit/case_analysis_complete.csv \
  --tempered-root /path/to/usgs_tempered_full_233 \
  --ess-root /path/to/usgs_tempered_ess_extension \
  --priority-root /path/to/usgs_tempered_priority_a_16 \
  --recovery-root /path/to/usgs_tempered_recovery_likely_19 \
  --recovery-root /path/to/usgs_tempered_recovery_pilot_23 \
  --recovery-root /path/to/usgs_tempered_recovery_accessible_7 \
  --recovery-root /path/to/usgs_tempered_recovery_promoted_7 \
  --recovery-root /path/to/usgs_tempered_recovery_hard_remaining \
  --recovery-root /path/to/usgs_tempered_hpaqp71_warm_extension \
  --output docs/studies/usgs-tracerlpm \
  --generated-on 2026-12-09
```

The command checks the publication counts before writing: 900 deterministic
cases and 705 standard posterior cases, all qualified after the registered
targeted extensions. A changed scientific campaign must update these registered
expectations and the manuscript together.

Reader-facing aggregate figures and Markdown can be refreshed from the frozen,
checked-in catalogue without access to the raw campaign chains:

```console
python -m scripts.article.usgs.refresh_site \
  --output docs/studies/usgs-tracerlpm
```

This documentation-only path does not execute a forward model, optimizer or
sampler. It rewrites the nine aggregate figures, their machine-readable source
tables, the reader pages and the visualization provenance manifest.

The repository copy is checked without external raw chains by:

```console
python -m scripts.article.usgs.validate_article_evidence \
  --output /path/to/article_evidence_contract.json
```

This validator requires the 900/705 populations, the 705 qualified cases, the
registered warm-restart source and the matching reader-facing report. It hashes
the compact catalogue and metadata for packaging; it is a frozen-evidence check,
not a substitute for archiving the raw retained chains.
