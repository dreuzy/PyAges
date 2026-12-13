# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file checks the unit labels attached to observed tracer concentrations.

"""Make concentration units explicit and consistent before calculations start.

Why this check exists
---------------------
A concentration value such as ``12.4`` is scientifically unusable without its
unit. Moreover, ``TU`` and ``pmC`` represent different quantities and must never
be combined silently. This file therefore checks labels as soon as observations
enter PyAges.

The *reference spelling* is called the *canonical spelling* in some code names.
It means the single spelling PyAges uses for a known unit. For example:

* ``"TU"`` is accepted, while ``"tu"`` is rejected with a suggestion to use
  ``"TU"``;
* ``"pmC"`` is accepted, while ``"pcm%"`` is rejected with a suggestion;
* blank labels and placeholders such as ``"unknown"`` are rejected;
* a custom unit name is accepted, but later comparisons require exactly the
  same spelling.

Checking is not conversion
--------------------------
These functions clean and compare labels. They never change numerical
concentrations from one unit system to another. If one row for tracer ``cfc11``
uses ``pptv`` and another uses a different label, PyAges stops and asks for a
consistent input instead of guessing a conversion.
"""

from __future__ import annotations

from collections.abc import Iterable

_CANONICAL_UNITS = (
    "pptv",
    "TU",
    "pmC",
    "fraction_modern",
    "fraction_initial",
    "mol/l",
    "mg/L",
    "mol",
    "Bq/L",
    "dpm/ccKr",
    "TU_equivalent",
)
_CANONICAL_BY_CASEFOLD = {unit.casefold(): unit for unit in _CANONICAL_UNITS}
_NON_CANONICAL_UNIT_SUGGESTIONS = {
    "pcm%": "pmC",
    "%modern": "pmC",
}
_PLACEHOLDERS = {"0", "-", "n/a", "na", "none", "null", "unknown"}


def validate_unit_label(value: object, *, context: str) -> str:
    """Return one clean, explicit unit label or explain why it is unusable.

    Surrounding spaces are removed. Known units must then use their reference
    spelling. Unknown labels remain available for custom tracers, but two
    different labels are never assumed to be equivalent.

    ``context`` is the human-readable location included in an error message,
    for example ``"Concentration unit at row 3"``.
    """
    if not isinstance(value, str):
        raise ValueError(f"{context} must be an explicit text value")
    unit = value.strip()
    if not unit or unit.casefold() in _PLACEHOLDERS:
        raise ValueError(f"{context} must be an explicit, non-placeholder unit")

    canonical = _NON_CANONICAL_UNIT_SUGGESTIONS.get(unit.casefold())
    if canonical is None:
        canonical = _CANONICAL_BY_CASEFOLD.get(unit.casefold())
    if canonical is not None and unit != canonical:
        raise ValueError(
            f"{context} uses non-canonical unit {unit!r}; use {canonical!r}"
        )
    return unit


def normalize_observation_units(
    elements: Iterable[object],
    units: Iterable[object],
) -> tuple[list[str], dict[str, str]]:
    """Check every observation row and summarize one unit per tracer.

    ``elements`` contains tracer names and ``units`` contains the corresponding
    row-by-row unit labels. The two sequences must have the same length.

    For example, inputs equivalent to::

        elements = ["cfc11", "cfc11", "c14"]
        units = ["pptv", "pptv", "pmC"]

    return the cleaned row labels plus this summary::

        {"cfc11": "pptv", "c14": "pmC"}

    If the two ``cfc11`` rows use different units, the function raises an error
    naming the tracer and the conflicting row.
    """
    normalized = []
    by_tracer: dict[str, str] = {}
    for row, (element, raw_unit) in enumerate(zip(elements, units, strict=True)):
        tracer = str(element)
        unit = validate_unit_label(
            raw_unit,
            context=f"Concentration unit at row {row}",
        )
        previous = by_tracer.get(tracer)
        if previous is not None and previous != unit:
            raise ValueError(
                f"Tracer {tracer!r} uses inconsistent observation units: "
                f"{previous!r} and {unit!r} (row {row})"
            )
        by_tracer[tracer] = unit
        normalized.append(unit)
    return normalized, by_tracer


__all__ = ["normalize_observation_units", "validate_unit_label"]
