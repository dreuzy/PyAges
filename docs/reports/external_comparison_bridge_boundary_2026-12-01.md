:orphan:

# External comparison bridges: boundary and reproducibility decision

Date: 1 December 2026

## Decision

PyAges should retain a thin, portable, project-owned validation layer for every
external comparison that supports an article or reviewer-response result. The
external software, execution environment, and large raw outputs should remain
outside the installable package and ordinary Git history. A frozen publication
archive must reunite both sides.

This gives three distinct boundaries. They must not be described as one
generic “PyTracerLab bridge”.

| Comparison | Verified implementation | Repository role | Current claim boundary |
| --- | --- | --- | --- |
| PyAges–TracerLPM | `validation/tracerlpm/`, including the local coordinate adapter and the external Excel runner | Versioned validation source, configurations, tests, and small references | Supports the reported forward and paired-inversion evidence subject to the documented Excel/XLL requirements |
| PyAges MH–DREAM family | External Git repository `sampler-comparison-bridge`, audited clean at commit `7bb9411e567ce2ae5498edccdaa831ff5b898846` | Keep the executable bridge external; retain its decision note and archive a source snapshot with the campaign | Supports only the scoped RC1-M2 sampler comparison; it is not a test of PyTracerLab's DREAM implementation |
| PyAges–PyTracerLab | An additional external bridge is reported by the author, but no executable copy or installed PyTracerLab distribution was found in the audited workspace | Reserve `validation/pytracerlab/` for the portable retained layer after recovery and audit | PyTracerLab remains a source-based functional comparison; no new direct numerical or performance claim is accepted yet |

## Audit observations

The repository contains PyTracerLab comparison prose and source references but
no PyTracerLab import, runtime dependency, case configuration, adapter, or
result parser. Searches covered the PyAges checkout, `C:\pyages-runs`, the
other repositories under `C:\codes`, known PyAges environments, external
comparison workspaces, and common user work directories. The local Python
environments inspected did not contain an installed PyTracerLab distribution.

The advanced bridge that was recovered under
`C:\pyages-external\sampler-comparison-bridge` calls a PyAges posterior target
from BayesianTools DREAMzs through reticulate and also records a PyDREAM
compatibility attempt. Its source is clean at the commit above, but it has no
configured remote. A commit identifier alone is therefore insufficient for
long-term reproduction: its project-owned source must be copied into the
frozen evidence archive. Copying that source into `pyages/` would incorrectly
turn a separate sampler feasibility study into product code.

## What belongs in the PyAges repository

For a recovered PyTracerLab comparison, retain under
`validation/pytracerlab/`:

- bridge and post-processing source authored for the PyAges comparison;
- declarative cases, shared inputs when redistributable, mappings, units,
  bounds, seeds, numerical controls, and qualification thresholds;
- small expected outputs needed by regression tests;
- tests that protect coordinate conversion, case identity, provenance,
  result parsing, and failure handling;
- an environment specification with exact external versions and distribution
  hashes, but no project runtime dependency;
- a concise command-to-output map and third-party notices.

This retained layer should import PyAges only through public interfaces. If a
comparison needs an internal PyAges object, that dependency must be isolated in
one adapter and explicitly tested, as in the TracerLPM benchmark. PyTracerLab
must be imported lazily inside the external runner so that normal PyAges tests,
documentation builds, and installation remain independent of it.

## What remains outside Git

Keep the following in a dedicated external workspace during execution:

- virtual environments, R or Python installations, installed PyTracerLab,
  package caches, wheels, and cloned upstream repositories;
- GUI state and operating-system-specific settings;
- complete raw chains, large result trees, temporary conversions, exploratory
  plots, and verbose logs;
- non-redistributable or independently published third-party datasets;
- failed exploratory campaigns that are not needed to interpret a retained
  decision, except for compact failure records.

These exclusions reduce repository size and licensing risk; they do not remove
the obligation to archive evidence used by the article.

## What belongs in the frozen article archive

For every comparison that contributes a reported number, archive:

1. the exact project-owned bridge source and its commit;
2. the PyAges source revision or wheel and SHA-256;
3. the external package name, version, source or distribution URL, license,
   and SHA-256;
4. environment locks and platform information;
5. effective configurations, inputs, seeds, starts, bounds, and target hashes;
6. raw outputs needed to recompute diagnostics, including unsuccessful runs
   relevant to the interpretation;
7. normalized tables, figures, post-processing source, and their checksums;
8. a manifest mapping each article figure, table, or reviewer-response number
   to its command and retained artifacts.

The archive should be verifiable without access to the original absolute
paths. A small independent checksum verifier and a relative-path runbook are
required. When an upstream package cannot legally be redistributed, archive
its hash, exact acquisition record, environment lock, and installation
instructions instead of the package itself.

## Gate before changing the manuscript statement

The current response states that no direct PyAges–PyTracerLab performance test
was run. Keep that statement until the reported bridge has been recovered and
all of these questions have evidence-backed answers:

- Which PyTracerLab release and source revision were actually executed?
- Which PyAges revision, target, tracers, LPMs, units, and parameter mappings
  were used?
- Are the cases paired and scientifically comparable rather than merely
  runnable in both tools?
- Are seeds, bounds, objectives, stopping rules, and evaluation budgets
  matched or explicitly distinguished?
- Can the complete retained result be replayed from a clean workspace?
- Is the source and result package included in the publication archive?

If the recovered work is only exploratory or duplicates evidence already
provided by TracerLPM, preserve it externally and report no new article result.
If it supplies unique, defensible evidence, retain the thin validation layer in
the repository and the complete campaign in the archive.
