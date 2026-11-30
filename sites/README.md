# Site-specific studies

This directory contains observations, configuration, and workflows that belong
to a named study site. Site code can use the public `pyages` API, but it is not
part of the installed PyAges package.

## Boundary with other directories

- Put reusable scientific behavior in `pyages/`.
- Put generic runnable demonstrations in `examples/`.
- Put observations, site parameters, and study-specific orchestration here.
- Put independent cross-software qualification in `validation/`.

The current maintained site is `ploemeur/`. Its `data/`, `params/`,
`observations/`, and `workflows/` directories form the active study interface;
dated material under a study's `archive/` directory is retained for provenance
and is not an active configuration.

Generated results must be written outside this source tree. See the
[Ploemeur study guide](../docs/studies/ploemeur.md) for maintained usage.
