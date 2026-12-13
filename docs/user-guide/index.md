# User Guide

This section collects installation, configuration, CLI usage, and extension
guides for day-to-day use of PyAges.

Use this guide by task:

- {doc}`tutorial` performs a first run and explains what was produced.
- {doc}`getting-started` installs PyAges and runs a minimal calibration.
- {doc}`configuration` documents the YAML inputs.
- {doc}`tracer-catalog` distinguishes technically tested, idealized,
  site-specific, illustrative, and qualified tracer definitions.
- {doc}`configuration-compatibility` gives a field-by-field, scientifically
  cautious update procedure for older configurations.
- {doc}`concentrations` defines the observation-table schema and validation.
- {doc}`convolution` explains direct forward calculations, finite histories,
  diagnostics, batches, and numerical controls.
- {doc}`calibration` explains method choice, retention, diagnostics, and
  reproducibility.
- {doc}`mcmc-strategies` is the practical decision guide for proposal tuning,
  transformed coordinates, multiple move sizes, longer runs, and the optional
  explicitly enabled tempered fallback.
- {doc}`multichain-mh` gives the end-to-end multi-chain MH procedure, including
  qualification, failure handling, and trace inspection; its
  {ref}`in-memory run map <multichain-mh-in-memory-record>` shows where
  proposal-tuning chains, production chains, diagnostic matrices, and pooled samples
  live.
- {doc}`cli-flags` lists command-line overrides.
- {doc}`running-examples` describes the maintained examples.
- {doc}`extending` selects the right layout for LPM and tracer extensions;
  {doc}`adding-lpm` and {doc}`adding-tracer` give the detailed contracts.
- {doc}`radioactive-tracer-pairs` gives practical examples for coupled
  tritium/helium-3, ideal krypton-81, and ideal chlorine-36 responses.
- {doc}`external-lpm-quickstart` creates and verifies a separately installed
  LPM package; {doc}`external-lpm-models` is the complete plugin reference.
- {doc}`external-tracers` documents separately installed, data-only tracer
  packages.

The installed `pyages` command is the supported entry point. Discover the
models and tracers present in your installation rather than relying on a static
list:

```bash
pyages list lpms
pyages list tracers
```

For the relationship between the main scientific objects, see
{doc}`../architecture`.

```{toctree}
:maxdepth: 1

tutorial
getting-started
running-examples
configuration
tracer-catalog
configuration-compatibility
concentrations
convolution
calibration
mcmc-strategies
multichain-mh
cli-flags
extending
adding-lpm
external-lpm-quickstart
external-lpm-models
adding-tracer
radioactive-tracer-pairs
external-tracers
```
