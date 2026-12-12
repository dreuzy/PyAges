# Tracer qualification procedure

This page is the maintainer contract for adding or changing a packaged tracer.
The public interpretation and current catalogue are in
{doc}`../user-guide/tracer-catalog`.

## One qualification field

Every built-in tracer YAML must declare one field:

```yaml
qualification: qualified
```

This is a repository review policy for definitions distributed by PyAges, not
a requirement of the loader schema. User, external-provider, and legacy YAML
files may omit `qualification`; the loader then records no qualification and
retains historical availability. No migration is required for files that never
declared status metadata.

| Value | Meaning | Ordinary catalogue |
| --- | --- | --- |
| `qualified` | Inputs, assumptions, provenance, and representative responses have project-reviewed scientific evidence. | shown |
| `idealized` | The equation is intentional and useful, but explicitly omits documented real-system corrections. | shown |
| `site_specific` | Interpretation requires local inputs or calibration and is not portable as packaged. | hidden |
| `illustrative` | The definition demonstrates numerical behavior or supplies a synthetic test response; it is not field evidence. | hidden |
| `incomplete` | A required scientific or numerical component is unresolved; `pyages check tracer` must fail. | hidden |

Catalogue visibility and warning behavior are derived from this value; they
are not separately declared. Technical checks remain executable evidence and
must not be replaced by a self-reported `tested` label.

## Required review record

Before changing a built-in definition to `qualified`, record and review:

- exact modeled quantity and unit;
- equation implemented by `Tracer.get_concentration()`;
- input-data origin, license, retrieval date, and persistent citation;
- every transformation from source material to runtime data;
- spatial, temporal, climatic, and hydrogeochemical applicability;
- decay, production, exchange, degradation, and mixing assumptions;
- uncertainty and extrapolation policy;
- independent reference values or field observations;
- scientific reviewer and review date.

The YAML `scientific_scope` must summarize the model, included processes,
excluded processes, limitation, and source. Detailed dataset provenance belongs
in `NOTICE-DATA.md`; transformation material belongs under `data_core/sources/`
and must not become a runtime dependency.

## Executable gates

Run at least:

```console
pyages check tracer NAME
python -m pytest -q tests/tracer tests/convolution
python -m pytest -q tests/test_documentation_contracts.py
python -m sphinx -W --keep-going -b html docs docs/_build/html
```

The checker verifies construction, qualification metadata, file provenance, recharge
structure, finite responses, and whether the response changes over the
configured recharge-date/age range. A constant stable input is not age
sensitive: it may pass with `qualification: illustrative`, but it must fail if
classified as `qualified` or `idealized`.

Tests for a qualified contribution must add independent numerical expectations;
tests that merely repeat values from the same YAML are insufficient scientific
evidence.

## Qualification transitions

Use these transitions rather than changing a label alone:

1. `incomplete` to another value: supply every active numerical input and make
   the technical checker pass.
2. `illustrative` to `idealized`: define a deliberate
   equation, correct units, scope, exclusions, and analytical response tests.
3. any qualification to `qualified`: complete the review record, source audit,
   independent validation, and maintainer scientific review.

Never use a qualification change to conceal an unresolved unit, chemical basis,
reaction pathway, provenance gap, or zero response.

## Current quarantined definitions

| Name | Reason for quarantine | Evidence needed before reconsideration |
| --- | --- | --- |
| `SO4` | Constant stable response is mathematically independent of age. | Sourced non-constant or reactive model, explicit sulfate/isotope quantity, geochemical scope, and validation. |
| `NO3` | No active source; legacy candidates have unresolved provenance and concentration basis. | Selected local history, NO3-versus-N basis, denitrification assumptions, uncertainty, and validation. |
| `Li` | Arbitrary constant accumulation rate is a synthetic mean-age clock, not a universal Li model. | Site-specific release and initial-concentration model, process controls, rate uncertainty, and independent ages. |

Keep these definitions accessible by exact name for reproducibility. Do not add
them to examples, qualification defaults, or feature summaries as field-ready
age tracers.
