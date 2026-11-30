# Extending LPMs and Tracers

PyAges supports both kinds of scientific extension used by a groundwater-age
workflow: a new lumped parameter model (LPM) and a new tracer. Extensions can
live in the PyAges source tree, in a project-specific data directory, or in a
separately installed plugin package.

## Choose where the extension belongs

| Need | Recommended layout | Detailed guide |
| --- | --- | --- |
| Contribute a built-in LPM | PyAges source tree | {doc}`adding-lpm` |
| Maintain an LPM independently | Installed entry-point plugin | {doc}`external-lpm-quickstart`, then {doc}`external-lpm-models` |
| Contribute a built-in tracer | PyAges source tree | {doc}`adding-tracer` |
| Keep tracer data with one project | Project-specific tracer root | {doc}`adding-tracer` |
| Publish tracer data independently | Installed data-only plugin | {doc}`external-tracers` |

Start from a generated, tested skeleton rather than copying an existing model
or tracer and silently retaining its scientific assumptions:

```bash
# LPM contributed to PyAges or maintained as a separate package
pyages new lpm my_model --base scipy
pyages new lpm my_model --base scipy --layout plugin

# Tracer contributed to PyAges or maintained as a separate package
pyages new tracer my_tracer
pyages new tracer my_tracer --layout plugin
```

For an LPM that is not a single SciPy continuous distribution, use
`--base root`. For a project-specific tracer root, add for example
`--output project-data/tracers` and configure that same directory under
`tracers.data_directory`.

## Common extension workflow

1. Generate the source or plugin layout.
2. Replace every placeholder with the intended equations, parameter domains,
   units, recharge data, decay assumptions, provenance, and citations.
3. Install the package when using a plugin layout, then confirm discovery with
   `pyages list lpms` or `pyages list tracers`.
4. Run the appropriate integration checker:

   ```bash
   pyages check lpm my_model
   pyages check tracer my_tracer
   # A project-specific tracer root can be selected explicitly:
   pyages check tracer my_tracer --directory project-data/tracers
   ```

5. Run the provider's own scientific tests. When contributing to PyAges, also
   run the focused repository suites documented in {doc}`../dev/testing`.
6. Build the package and documentation from a clean environment before
   release.

## What the integration check establishes

| Extension | Checked automatically | Still required from the provider |
| --- | --- | --- |
| LPM | construction and provenance; parameter-file consistency; finite moments; vectorized PDF, CDF, and inverse-CDF invariants; convolution-strategy methods; continuous constant and affine convolution identities; mixture linearity where applicable | analytical identities, limiting regimes, independent reference values, justified domains and priors, identifiability, and hydrogeological suitability |
| Tracer | construction and provenance; canonical recharge chronology; finite and increasing data; a valid source; finite scalar and vector responses | cited source data, units and transformations, recharge interpretation, decay or production assumptions, representative scientific cases, and independent reference values |

A successful `pyages check` result is therefore necessary technical evidence,
not proof that an extension is scientifically correct or appropriate for a
particular site.

## Test and publication references

{doc}`../dev/testing` explains the test scopes, the focused commands for each
extension type, the evidence supplied by every test family, and the limits of
that evidence. {doc}`../dev/test-inventory` is generated from the current
pytest collection and lists the collected cases module by module.
{doc}`../dev/ci` describes the automated jobs. These pages, this extension
hub, and the detailed LPM and tracer guides are all part of the Sphinx tree
built by Read the Docs.
