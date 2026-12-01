# Tracer qualification procedure

This page is the maintainer contract for adding or changing a packaged tracer.
The public interpretation and current catalogue are in
{doc}`../user-guide/tracer-catalog`.

## Two independent status axes

Every built-in tracer YAML must declare all three fields:

```yaml
implementation_status: tested
scientific_status: qualified
recommended_for_age_inference: true
```

`implementation_status` accepts:

| Value | Meaning |
| --- | --- |
| `tested` | The active YAML is complete, constructible, and covered by technical response tests. |
| `incomplete` | A required scientific or numerical component is unresolved. `pyages check tracer` must fail. |

`scientific_status` accepts:

| Value | Meaning |
| --- | --- |
| `qualified` | Inputs, assumptions, provenance, and representative responses have project-reviewed scientific evidence. |
| `idealized` | The equation is intentional and useful, but explicitly omits real-system corrections. |
| `site_specific` | Interpretation requires local inputs or calibration and is not portable as packaged. |
| `illustrative` | The definition demonstrates numerical behavior and must not be interpreted as field evidence. |
| `legacy_unverified` | Retained historical material has not completed the current evidence review. |
| `unspecified` | Backward-compatible value for older external providers; it is forbidden for built-in definitions. |

`recommended_for_age_inference` controls default built-in catalogue visibility.
It is a project recommendation, not a claim of universal site suitability.

## Required review record

Before changing a built-in definition to `qualified` or setting
`recommended_for_age_inference: true`, record and review:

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

The checker verifies construction, status metadata, file provenance, recharge
structure, finite responses, and whether the response changes over the
configured recharge-date/age range. A constant stable input is not age
sensitive: it may pass as an explicitly non-recommended illustration, but it
must fail if advertised as recommended for age inference.

Tests for a qualified contribution must add independent numerical expectations;
tests that merely repeat values from the same YAML are insufficient scientific
evidence.

## Status transitions

Use these transitions rather than changing a label alone:

1. `incomplete` to `tested`: supply every active numerical input and make the
   technical checker pass.
2. `legacy_unverified` or `illustrative` to `idealized`: define a deliberate
   equation, correct units, scope, exclusions, and analytical response tests.
3. any status to `qualified`: complete the review record, source audit,
   independent validation, and maintainer scientific review.
4. `recommended_for_age_inference: false` to `true`: demonstrate age
   sensitivity and explain the valid interpretation domain in the public
   catalogue.

Never use a status change to conceal an unresolved unit, chemical basis,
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
