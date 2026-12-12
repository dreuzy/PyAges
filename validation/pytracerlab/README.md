# PyAges–PyTracerLab validation boundary

This directory is the repository boundary for a reproducible PyAges–PyTracerLab
comparison. It is intentionally outside `pyages/` and is not included in the
installed PyAges package.

No executable PyTracerLab bridge is accepted here yet. An author-reported,
more advanced external bridge was not located during the 1 December 2026
workspace audit. Until its source revision, license boundary, configurations,
and retained results have been identified, it must not be used to support a
new manuscript performance or numerical-agreement claim.

The existing external DREAM-family comparison is not this bridge. It compares
PyAges MH with BayesianTools DREAMzs and PyDREAM on PyAges posterior targets;
it does not call or qualify PyTracerLab.

## Material to version here

Once the external PyTracerLab work has been recovered and audited, copy only
the small, project-owned and portable layer required to understand and rerun
the comparison:

- a README defining the scientific question and claim boundary;
- bridge source written for the comparison, without copied PyTracerLab code;
- versioned case definitions, parameter and unit mappings, seeds, and
  tolerances;
- environment specifications pinning the PyTracerLab release and distribution
  hash, while keeping it an external validation dependency;
- small reference fixtures and machine-readable accepted summaries;
- focused tests for mappings, case expansion, provenance, and result parsing;
- third-party attribution and redistribution notes.

Every retained result must record the PyAges commit or wheel hash, the bridge
commit, the PyTracerLab version and distribution hash, the complete effective
configuration, input hashes, seeds, platform information, and output hashes.

## Material that remains external

Do not commit virtual environments, installed packages, copied upstream source,
wheels, caches, GUI state, temporary downloads, or machine-specific paths.
Large raw chains, complete campaign outputs, plots, and logs belong below an
external run root during execution and in the frozen article archive if they
support a reported result. Third-party data stay external unless their license
and provenance explicitly permit redistribution.

## Acceptance gate

A recovered bridge can move from external exploration to retained validation
only after all of the following are true:

1. its clean source revision and ownership are known;
2. PyTracerLab and every external input have exact versions and hashes;
3. the comparison is replayed from a clean, recorded PyAges revision;
4. portable configurations and the small bridge tests pass independently of
   the original working directory;
5. each manuscript or reviewer-response number maps to a retained result and
   command;
6. the complete source and evidence are included in the reproducibility
   archive and its checksum manifest.

See
[`docs/reports/external_comparison_bridge_boundary_2026-12-01.md`](../../docs/reports/external_comparison_bridge_boundary_2026-12-01.md)
for the audit decision and the separation from TracerLPM and the external
DREAM-family study.
