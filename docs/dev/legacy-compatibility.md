# Legacy and compatibility boundaries

PyAges keeps historical behavior only when it protects a documented user
contract or makes a scientific result reproducible. The word *legacy* does not
mean that all such code is dead code. It identifies behavior whose purpose is
compatibility rather than the preferred implementation for a new study.

## Current inventory

| Category | Current examples | Contract | Preferred route |
| --- | --- | --- | --- |
| Public compatibility data | The `obj_function` result column and the corresponding inversion-summary key | Persisted result schema; removal requires the public deprecation process | Use the explicit objective and diagnostic names documented in {doc}`../reference/outputs`; retain `obj_function` when reading or writing the current result schema |
| Forwarding method names | `mean_value()`, `mean_values_at_sampling_dates()`, and `fill_missing_errors_from_means()` | Public callers may still use them; each forwards to one canonical calculation | Use `uniform_response_scale()`, `response_scales_at_sampling_dates()`, and `fill_missing_errors_from_scales()` |
| Historical numerical convention | `ConvolutionSettings(integration_backend="legacy_tracerlpm_dm")` and the public legacy convolution result/helpers | Explicit, opt-in reproducibility surface for TracerLPM comparisons | Use the default `continuous` backend for new calculations |
| Historical recharge semantics | `sampling="left_cell"` and `outside_oldest="extend_oldest"` | Explicit scientific choices recorded in tracer and target provenance | Use the defaults unless a source study requires the historical convention |
| Configuration migration | Unversioned 1.x defaults and the mappings in {doc}`../user-guide/configuration-compatibility` | Input compatibility is handled at the validated configuration boundary | Write schema-3 configuration with canonical field names |
| Reproduction and audit tooling | `scripts/article`, validation adapters, archived manifests, and checksum-protected evidence | Research interface; historical evidence is immutable, but scripts are not installed public API | Use maintained launchers for a fresh run and preserve archived evidence byte for byte |

The installed package contains no active `DeprecationWarning` or
`FutureWarning` path at present. A compatibility name is therefore either a
current supported contract or an already removed pre-release name; it is not
silently scheduled for deletion.

## Numerical legacy is isolated and opt-in

The default convolution backend is `continuous`. PyAges never chooses the
TracerLPM compatibility backend because a model, tracer, or input file looks
old. A caller must select `legacy_tracerlpm_dm`, and unsupported model/backend
combinations fail instead of falling back to a different convention.

The implementation is isolated in `pyages.convolution.legacy_tracerlpm`; the
normal convolution dispatcher owns the small selection boundary. This
separation is intentional even though it leaves two numerical routes: merging
the historical loop into continuous integration would make both algorithms
harder to inspect and would risk changing the reference calculation. The
backend, its date flooring, midpoint convention, stopping rule, cache, and
diagnostics are covered by focused compatibility tests. See
{doc}`../user-guide/convolution` for user-facing selection and provenance.

Direct helpers exported by `pyages.convolution` exist for numerical audits and
reference comparisons. Application code should normally select the backend on
`ConvolutionSettings`, so it still receives the standard diagnostics and
provenance path.

## Rules for new code

1. Put new behavior behind the canonical API. Do not add a second alias merely
   to avoid updating unreleased or repository-internal callers.
2. Keep compatibility translation at an input, output, or dispatch boundary.
   Do not spread historical branches through LPM formulae, likelihoods, or
   sampler hot paths.
3. Make every non-default scientific convention explicit and include it in
   provenance. Do not infer a legacy mode from filenames or data shape.
4. Preserve historical archives; generate new evidence beside them rather than
   rewriting their manifests, checksums, or outputs.
5. Test the canonical route and every retained compatibility route. A forwarding
   alias needs an equality test; a numerical backend needs reference and failure
   tests.

## Removal criteria

A package-level compatibility symbol or field follows the policy in
{doc}`../reference/public-api`: announce it in the changelog, emit a
deprecation warning for the documented interval, provide a migration, and
remove it only in an allowed incompatible release. A numerical convention also
requires updated golden references and an explicit statement that the affected
historical comparison is no longer supported.

Repository scripts have a different boundary. An unreferenced one-off helper
may be removed after confirming that no maintained launcher, manifest,
documentation page, or test names it. Immutable outputs remain archived even
when the script that originally produced them is superseded.

## Audit checklist

Use these checks before accepting a compatibility change:

```bash
python -m ruff check pyages
python -m scripts.maintenance.check_qualified_docstrings
python -m pytest -q tests/convolution tests/test_public_docstrings.py \
  tests/test_documentation_contracts.py
python -m sphinx -E -a -W --keep-going -b html docs docs/_build/html
```

Search separately for `legacy`, `historical`, `compatibility alias`, and
deprecation warnings. A raw word count is not a removal list: documentation
often uses *historical* to distinguish archived evidence from a current run,
while scientific prose uses *historical tracer input* in its ordinary domain
sense.
