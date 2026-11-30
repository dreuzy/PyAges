# RC2 M1 tracer capability and version boundary

Date: 29 November 2026

## Decision

Only the clarification of the coupled 3H and tritiogenic 3He calculation is
appropriate for the revised 1.0.2 manuscript. The normalized `81Kr` and
`36Cl_ideal` definitions belong to the current Unreleased development state.
They must not be described as capabilities used by the frozen 1.0.2 campaign.

The campaign boundary is commit
`54fc246d2370f7bdc7dadef94ed1a8765c957499`. No campaign output, manifest,
archive, result, release, or tag is changed by this note.

## Compatibility audit

| Topic | Frozen 1.0.2 evidence | Current development evidence | Editorial decision |
| --- | --- | --- | --- |
| Coupled 3H and tritiogenic 3He | `examples/natural/holten/holten_reproduction.py` and `examples/natural/holten/holten_four_bin.py` already implement a common effective tritium input, first-order decay, a stable retained daughter, and conservation of parent plus daughter. | `pyages/tracer/parent_daughter.py` moves the same response into a reusable component; the Holten call sites now pass the recharge date explicitly. | Clarify the scientific assumptions in Sect. 4.1. Do not present the generic reusable component as a released 1.0.2 feature. |
| `81Kr` | Absent from the frozen commit and from the canonical campaign. | `data_core/data_tracer/81Kr/81Kr.yaml` defines an ideal normalized radioactive-decay response with recharge value 1 `fraction_modern` and a 229,000-year half-life. | Keep in reserve for the next software version and for a future versioned capability table. Do not add to the 1.0.2 Results or campaign description. |
| `36Cl_ideal` | Absent from the frozen commit and from the canonical campaign. | `data_core/data_tracer/36Cl_ideal/36Cl_ideal.yaml` defines an ideal normalized response with recharge value 1 `fraction_initial` and a 301,000-year half-life. | Keep in reserve for the next software version. Always retain the `_ideal` suffix and explicit scientific exclusions. |

The Holten refactor is mathematically equivalent at the response level. In the
frozen implementation, the common input was evaluated from sample date minus
saturated age minus the two-year vadose delay. In the current implementation,
the call site first supplies sample date minus saturated age and the shared
input then subtracts the vadose delay. Both routes evaluate the same recharge
history and apply the same parent and stable-daughter equations. This audit
does not authorize any change to the frozen numerical results.

## Small manuscript change

The following paragraph is inserted after the main Holten tracer-convention
paragraph in Sect. 4.1:

> The coupled calculation uses a first-order tritium decay rate λ =
> ln(2)/12.32 yr⁻¹ and a single effective recharge input for both observables.
> Each unit of ³H lost by decay is counted as one tritium-equivalent unit of
> retained tritiogenic ³He, so the modeled pair is conservative. This
> formulation assumes a stable daughter and full retention after saturated
> recharge; it does not model subsequent gas exchange or loss.

This paragraph makes the assumptions already used by the frozen Holten
calculation explicit. It does not add a new tracer, alter the Holten campaign,
or change any reported value.

## Current software controls

The following targeted checks were run against the current worktree without
starting any calibration or MCMC chain:

- `python -m pytest -q tests/tracer/test_parent_daughter.py -x`: 18 passed;
- `python -m pytest -q tests/examples/test_holten_reproduction.py -x`: 3 passed;
- `python -m pytest -q tests/tracer/test_distributed_tracer_contracts.py -x`:
  12 passed.

These checks support software behavior only. They are not field validation of
the 3H/3He, 81Kr, or chlorine-36 dating methods.

## Scientific sources and limits

- The Holten 3H/3He assumptions remain tied to the submitted study and to
  Solomon and Cook (2000), already cited in the manuscript.
- IAEA TECDOC 2061 reports 81Kr abundance relative to modern atmospheric
  krypton, a half-life of 229,000 years, and required contamination and input
  history corrections:
  <https://www-pub.iaea.org/MTCD/Publications/PDF/TE-2061web.pdf>.
- Chapter 6 of the IAEA guide reports a 36Cl half-life of 301,000 +/- 4,000
  years and explains that real applications must separate radioactive decay
  from chloride and subsurface-production effects:
  <https://www-pub.iaea.org/MTCD/Publications/PDF/Pub1587_web.pdf>.

The current `81Kr` definition is therefore an ideal normalized software
response, not a complete data-reduction workflow. The current `36Cl_ideal`
definition is not a complete chlorine-36 dating model: it excludes the
site-specific initial ratio, changes in total chloride, subsurface production,
secular-equilibrium effects, and the nuclear-test pulse.

## Claims deliberately not added to the manuscript

- `81Kr` or `36Cl_ideal` was used in the 1.0.2 campaign.
- The current worktree features were available in the frozen release.
- The software tests validate either tracer on field data.
- The ideal chlorine-36 definition supplies a defensible age without
  site-specific normalization and geochemical corrections.
- The generic parent-stable-daughter component changes the Holten scientific
  model or justifies new Holten numerical results.

## Use for RC2 M1

This note can support the tracer-capability part of the versioned comparison
requested in RC2-M1. The comparison must distinguish four levels: present in a
specified software version, documented, covered by a software test, and
demonstrated in a scientific application. For PyAges 1.0.2, only the
study-specific Holten 3H/3He calculation may be described as used in the
manuscript campaign. The two normalized old-groundwater definitions should be
revisited when the next software version is frozen.

## Human decisions still required

- decide whether the future comparison table describes only released 1.0.2
  capabilities or also has a clearly separated current-development column;
- approve any future claim that the normalized 81Kr or `36Cl_ideal`
  definitions are ready for scientific use beyond idealized calculations;
- decide whether this reserve evidence is cited in the public reviewer reply
  or retained only as author support.
