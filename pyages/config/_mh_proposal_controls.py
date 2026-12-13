# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Shared names and validation for user-facing MH proposal controls.

The YAML model and the immutable calibration runner both consume these values.
Keeping their vocabulary and vector validation here prevents the two
configuration boundaries from drifting apart.
"""

from __future__ import annotations

import math
from collections.abc import Iterable

SINGLE_STEP_SIZE = "single_step_size"
MULTIPLE_STEP_SIZES = "multiple_step_sizes"
PHYSICAL_COORDINATES = "physical"
BOUNDED_LOGIT_COORDINATES = "bounded_logit"

PROPOSAL_STRATEGIES = frozenset({SINGLE_STEP_SIZE, MULTIPLE_STEP_SIZES})
PROPOSAL_COORDINATE_SYSTEMS = frozenset(
    {PHYSICAL_COORDINATES, BOUNDED_LOGIT_COORDINATES}
)

DEFAULT_STEP_SIZE_MULTIPLIERS = (0.25, 1.0, 3.0)
DEFAULT_STEP_SIZE_PROBABILITIES = (0.2, 0.7, 0.1)


def _finite_numeric_tuple(
    values: Iterable[float],
    *,
    field_name: str,
) -> tuple[float, ...]:
    """Return a detached finite vector and reject booleans explicitly."""
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{field_name} must be a sequence of numbers")
    try:
        raw_values = tuple(values)
    except TypeError as exc:
        raise ValueError(f"{field_name} must be a sequence of numbers") from exc
    if any(isinstance(value, bool) for value in raw_values):
        raise ValueError(f"{field_name} must not contain boolean values")
    try:
        normalized = tuple(float(value) for value in raw_values)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a sequence of numbers") from exc
    if any(not math.isfinite(value) for value in normalized):
        raise ValueError(f"{field_name} must contain only finite numbers")
    return normalized


def normalize_proposal_controls(
    *,
    strategy: str,
    coordinates: str,
    step_size_multipliers: Iterable[float] | None,
    step_size_probabilities: Iterable[float] | None,
) -> tuple[tuple[float, ...] | None, tuple[float, ...] | None]:
    """Validate proposal controls and materialize multi-step-size defaults.

    A single-step-size proposal deliberately carries no dormant vectors.  For
    ``multiple_step_sizes``, omitting both vectors selects the documented
    defaults; providing one requires providing the other.
    """
    if strategy not in PROPOSAL_STRATEGIES:
        choices = ", ".join(sorted(PROPOSAL_STRATEGIES))
        raise ValueError(f"proposal.strategy must be one of: {choices}")
    if coordinates not in PROPOSAL_COORDINATE_SYSTEMS:
        choices = ", ".join(sorted(PROPOSAL_COORDINATE_SYSTEMS))
        raise ValueError(f"proposal.coordinates must be one of: {choices}")

    if strategy == SINGLE_STEP_SIZE:
        if step_size_multipliers is not None or step_size_probabilities is not None:
            raise ValueError(
                "proposal step-size vectors are accepted only with "
                "strategy='multiple_step_sizes'"
            )
        return None, None

    if step_size_multipliers is None and step_size_probabilities is None:
        return DEFAULT_STEP_SIZE_MULTIPLIERS, DEFAULT_STEP_SIZE_PROBABILITIES
    if step_size_multipliers is None or step_size_probabilities is None:
        raise ValueError(
            "proposal.step_size_multipliers and "
            "proposal.step_size_probabilities must be configured together"
        )

    multipliers = _finite_numeric_tuple(
        step_size_multipliers,
        field_name="proposal.step_size_multipliers",
    )
    probabilities = _finite_numeric_tuple(
        step_size_probabilities,
        field_name="proposal.step_size_probabilities",
    )
    if len(multipliers) < 2 or any(value <= 0.0 for value in multipliers):
        raise ValueError(
            "proposal.step_size_multipliers must contain at least two positive values"
        )
    if len(probabilities) != len(multipliers) or any(
        value <= 0.0 for value in probabilities
    ):
        raise ValueError(
            "proposal.step_size_probabilities must match the multipliers "
            "and be positive"
        )
    if not math.isclose(sum(probabilities), 1.0, rel_tol=0.0, abs_tol=1.0e-12):
        raise ValueError("proposal.step_size_probabilities must sum to one")
    return multipliers, probabilities


__all__ = [
    "BOUNDED_LOGIT_COORDINATES",
    "DEFAULT_STEP_SIZE_MULTIPLIERS",
    "DEFAULT_STEP_SIZE_PROBABILITIES",
    "MULTIPLE_STEP_SIZES",
    "PHYSICAL_COORDINATES",
    "PROPOSAL_COORDINATE_SYSTEMS",
    "PROPOSAL_STRATEGIES",
    "SINGLE_STEP_SIZE",
    "normalize_proposal_controls",
]
