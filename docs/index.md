# PyAges Documentation

PyAges is a groundwater age-dating toolkit built around environmental tracers,
lumped-parameter models (LPMs), convolution, and calibration workflows.

The documentation is organized by audience: start with the user guide to run
PyAges and use the scientific and architecture pages to understand its
contracts. {doc}`Scientific reports <reports/index>` and
{doc}`archived notes <archive/index>` remain available for traceability but
are separated from task-oriented instructions because they are not user
guides.

Contributors should start with the {doc}`developer quickstart
<dev/getting-started>` and then use the {doc}`code tour <dev/code-tour>` to
locate a focused implementation and test surface.

PyAges 1.0.2 provides a
{doc}`multi-chain MH qualification workflow <user-guide/multichain-mh>` with
maintained synthetic, single-date, prior-active, and temporal profiles.

## Recent developments in the current source line

- {doc}`Extended continuous LPM families <examples/extended-lpm-families>`
  introduces bounded beta, generalized gamma, explicitly truncated Lomax, and
  smooth shape-free distributions; {doc}`science/lpm-reference` gives the
  complete equations and parameter contracts, including PEM and lognormal.
- {doc}`Binary-mixture recovery <examples/mixture-recovery>` demonstrates the
  generic `mixture` LPM together with
  {doc}`fixed-parameter calibration <user-guide/calibration>`.
- {doc}`Radioactive tracers and parent--stable-daughter pairs
  <user-guide/radioactive-tracer-pairs>` covers coupled tritium/helium-3 and
  the idealized `81Kr` and `36Cl_ideal` definitions.
- {doc}`Extending LPMs and tracers <user-guide/extending>` gives the single
  supported route for built-in, project-local, and installed extensions;
  {doc}`dev/testing` explains how each route is checked.

The {doc}`release notes <reference/changelog>` are the complete chronological
record. The pages above describe the behavior available in this checkout and
are built together by Read the Docs.

## Quality and validation

- {doc}`Scientific validation <science/validation>` explains the qualification
  layers, executable evidence, reported results, and limits of interpretation.
- {doc}`Testing <dev/testing>` maps each test family to its purpose, CI scope,
  evidence, and limitations.
- {doc}`Generated test inventory <dev/test-inventory>` lists every collected
  module with its type, short purpose, and case counts.
- {doc}`Continuous integration <dev/ci>` documents workflow triggers, jobs,
  permissions, artifacts, schedules, and failure semantics.

For a local build:

```bash
python -m pip install --upgrade -r install/bootstrap-constraints.txt
python -m pip install -c install/constraints.txt -e ".[docs]"
python -m sphinx -b html docs docs/_build/html
```

```{toctree}
:maxdepth: 2
:caption: Getting Started

overview
user-guide/index
```

```{toctree}
:maxdepth: 2
:caption: Concepts and Architecture

scientific-overview
scientific-methods
figures/figure1_overview
architecture
```

```{toctree}
:maxdepth: 2
:caption: Examples and Reference

examples/index
studies/index
reference/index
api/index
```

```{toctree}
:maxdepth: 1
:caption: Development

dev/index
```

```{toctree}
:maxdepth: 1
:hidden:

reports/index
archive/index
```
