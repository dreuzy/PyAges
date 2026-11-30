# Independent validation

This directory contains scientific and cross-software validation that must
remain independent from the implementation under `pyages/`. It is repository
evidence, not part of the installed Python package.

`tracerlpm/` currently contains:

- a C# runner under `src/` and its tests under `tests/`;
- Python benchmark configurations, adapters, references, and tests under
  `benchmark/`;
- small sample cases and configuration templates;
- PowerShell helpers for long-running external campaigns.

Build products and campaign outputs (`bin/`, `obj/`, `output/`, `work/`, and
generated benchmark directories) are intentionally ignored by Git. Reference
inputs and accepted comparison data are versioned because they are required to
interpret or reproduce validation results.

See the [TracerLPM validation guide](tracerlpm/README.md) before running or
updating a benchmark.
