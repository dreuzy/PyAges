# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Exact parameter transforms used by Metropolis--Hastings proposals.

The physical posterior is always evaluated in the model parameters.  A
proposal may nevertheless draw in an unconstrained coordinate system.  The
transform exposes the forward Jacobian so the proposal can include the exact
Hastings correction and leave the physical target unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence

import numpy as np
from numpy.typing import ArrayLike

from pyages.calibration.methods.mh._immutable import immutable_float_array


class TransformCoordinateError(ValueError):
    """Signal a finite coordinate that has no interior float representation."""


class ParameterTransform(Protocol):
    """Bidirectional coordinates and their forward Jacobian."""

    def forward(self, physical: ArrayLike) -> np.ndarray:
        """Map physical parameters to unconstrained coordinates."""
        ...

    def inverse(self, coordinates: ArrayLike) -> np.ndarray:
        """Map unconstrained coordinates to physical parameters."""
        ...

    def log_abs_det_forward_jacobian(self, physical: ArrayLike) -> float:
        """Return ``log |d coordinates / d physical|``."""
        ...


@dataclass(frozen=True)
class BoundedLogitTransform:
    r"""Map finite open intervals to the real line component by component.

    For bounds ``(a, b)`` the coordinate is

    ``z = log((theta - a) / (b - theta))``.

    Exact boundary values are deliberately rejected.  They represent a set of
    zero probability for continuous targets and do not have finite logit
    coordinates.  Callers must therefore choose strictly interior starts
    instead of silently clipping a physical state.
    """

    lower: np.ndarray
    upper: np.ndarray
    names: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate and own finite ordered bounds."""
        lower = np.array(self.lower, dtype=float, copy=True)
        upper = np.array(self.upper, dtype=float, copy=True)
        if lower.ndim != 1 or upper.shape != lower.shape or lower.size == 0:
            raise ValueError("transform bounds must be non-empty matching vectors")
        if not np.all(np.isfinite(lower)) or not np.all(np.isfinite(upper)):
            raise ValueError("logit transform requires finite bounds")
        if np.any(lower >= upper):
            raise ValueError("transform lower bounds must be below upper bounds")
        if not np.all(np.isfinite(upper - lower)):
            raise ValueError("transform bound widths must be finite")
        names = tuple(self.names)
        if names and len(names) != lower.size:
            raise ValueError("transform names must match the bound dimension")
        if len(set(names)) != len(names):
            raise ValueError("transform names must be unique")
        object.__setattr__(self, "lower", immutable_float_array(lower))
        object.__setattr__(self, "upper", immutable_float_array(upper))
        object.__setattr__(self, "names", names)

    @property
    def dimension(self) -> int:
        """Return the number of transformed parameters."""
        return int(self.lower.size)

    def _physical_array(self, physical: ArrayLike) -> np.ndarray:
        values = np.asarray(physical, dtype=float)
        if values.shape != self.lower.shape:
            raise ValueError("physical state and transform dimensions differ")
        if not np.all(np.isfinite(values)):
            raise ValueError("physical state must contain only finite values")
        if np.any(values <= self.lower) or np.any(values >= self.upper):
            raise ValueError(
                "logit-transformed parameters must be strictly inside their bounds"
            )
        return values

    def forward(self, physical: ArrayLike) -> np.ndarray:
        """Map one strictly interior physical state to the real line."""
        values = self._physical_array(physical)
        # Evaluating both distances directly remains finite next to either
        # bound.  Forming a scaled probability first can round it to exactly
        # one near the upper bound and spuriously produce +inf.
        return np.log(values - self.lower) - np.log(self.upper - values)

    def inverse(self, coordinates: ArrayLike) -> np.ndarray:
        """Map finite real coordinates to the open physical intervals."""
        values = np.asarray(coordinates, dtype=float)
        if values.shape != self.lower.shape:
            raise ValueError("coordinate state and transform dimensions differ")
        if not np.all(np.isfinite(values)):
            raise ValueError("transform coordinates must contain only finite values")
        # Evaluate from the nearest bound.  This avoids cancellation over most
        # of the representable range without overflowing exp().
        width = self.upper - self.lower
        physical = np.empty_like(values)
        nonnegative = values >= 0.0
        upper_tail = np.exp(-values[nonnegative])
        physical[nonnegative] = self.upper[nonnegative] - width[
            nonnegative
        ] * upper_tail / (1.0 + upper_tail)
        exp_values = np.exp(values[~nonnegative])
        physical[~nonnegative] = self.lower[~nonnegative] + width[
            ~nonnegative
        ] * exp_values / (1.0 + exp_values)
        # A finite coordinate can still lie beyond the range representable by
        # an interior physical float.  Clipping would collapse many proposal
        # coordinates onto one state and invalidate the proposal-density
        # ratio.  The sampler instead treats this explicit signal as an
        # ordinary rejected proposal, preserving the MH kernel.
        if np.any(physical <= self.lower) or np.any(physical >= self.upper):
            raise TransformCoordinateError(
                "transform coordinates exceed the representable open interval"
            )
        return physical

    def log_abs_det_forward_jacobian(self, physical: ArrayLike) -> float:
        r"""Return the log determinant of ``d z / d theta``.

        Component derivatives are
        ``(b-a) / ((theta-a) * (b-theta))``.
        """
        values = self._physical_array(physical)
        terms = (
            np.log(self.upper - self.lower)
            - np.log(values - self.lower)
            - np.log(self.upper - values)
        )
        return float(np.sum(terms))

    def forward_matrix(self, physical: np.ndarray) -> np.ndarray:
        """Transform a matrix containing one physical state per row."""
        values = np.asarray(physical, dtype=float)
        if values.ndim != 2 or values.shape[1] != self.dimension:
            raise ValueError("physical draws must have shape (draws, parameters)")
        if not np.all(np.isfinite(values)):
            raise ValueError("physical draws must contain only finite values")
        if np.any(values <= self.lower) or np.any(values >= self.upper):
            raise ValueError(
                "logit-transformed draws must be strictly inside their bounds"
            )
        return np.log(values - self.lower) - np.log(self.upper - values)


class _LpmTransformView(Protocol):
    """Minimal ordered-bound interface required from an LPM."""

    def get_param_names(self) -> Sequence[str]:
        """Return active parameter names in model order."""
        ...

    def get_calibration_range(self, key: str) -> tuple[float, float]:
        """Return one finite parameter calibration interval."""
        ...


def bounded_logit_from_lpm(lpm: _LpmTransformView) -> BoundedLogitTransform:
    """Build ordered finite logit bounds from an LPM-like object."""
    names = tuple(lpm.get_param_names())
    bounds = tuple(lpm.get_calibration_range(name) for name in names)
    return BoundedLogitTransform(
        lower=np.asarray([bound[0] for bound in bounds], dtype=float),
        upper=np.asarray([bound[1] for bound in bounds], dtype=float),
        names=names,
    )


__all__ = [
    "BoundedLogitTransform",
    "ParameterTransform",
    "TransformCoordinateError",
    "bounded_logit_from_lpm",
]
