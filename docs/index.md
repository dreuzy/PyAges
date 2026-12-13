# PyAges Documentation

PyAges is a groundwater age-dating toolkit built around environmental tracers,
lumped-parameter models (LPMs), convolution, and calibration workflows.

The documentation is deliberately layered: short task-oriented routes sit in
front of detailed scientific, API, validation, and maintenance references.
Choose the smallest route that answers the current question:

| Goal | Start here | Continue with |
| --- | --- | --- |
| Install and run a first case | {doc}`user-guide/tutorial` | {doc}`user-guide/configuration` and {doc}`reference/outputs` |
| Apply PyAges to data | {doc}`user-guide/index` | {doc}`examples/index` and {doc}`science/forward-model` |
| Diagnose or rescue MCMC | {doc}`user-guide/mcmc-strategies` | {doc}`user-guide/multichain-mh` and {doc}`science/inference` |
| Choose and interpret a tracer | {doc}`user-guide/tracer-catalog` | {doc}`user-guide/convolution` and {doc}`science/validation` |
| Audit equations and interpretation | {doc}`scientific-overview` | {doc}`scientific-methods`, {doc}`science/lpm-reference`, and {doc}`science/validation` |
| Extend or call the API | {doc}`user-guide/extending` | {doc}`reference/public-api` and {doc}`api/index` |
| Contribute to the code | {doc}`dev/getting-started` | {doc}`dev/code-tour`, {doc}`dev/testing`, and {doc}`dev/ci` |

The detailed scientific pages are intentionally long because a calculation
needs explicit equations, assumptions, units, defaults, provenance, and
limits. Dated audit reports and exploratory notes remain available through
direct links from the relevant pages and repository history, but are not part
of the normal Read the Docs navigation.

PyAges 1.1.0rc3 provides a
{doc}`multi-chain MH qualification workflow <user-guide/multichain-mh>` with
maintained synthetic, single-date, prior-active, and temporal profiles.
The {doc}`scientific workflow diagram <figures/figure1_overview>` gives a
one-page map of how inputs, forward calculations, inference methods, and
evidence fit together.

## Capabilities included in PyAges 1.1.0rc3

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
- {doc}`Tracer catalogue and scientific status <user-guide/tracer-catalog>`
  separates field-oriented, idealized, site-specific, and illustrative
  definitions and explains the quarantined `SO4`, `NO3`, and `Li` entries.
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
Field-site applications <studies/index>
reference/index
api/index
```

```{toctree}
:maxdepth: 1
:caption: Development

dev/index
```
