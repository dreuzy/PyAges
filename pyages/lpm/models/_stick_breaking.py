# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Convert unconstrained calibration coordinates into simplex weights."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.special import expit


def stick_breaking_weights(latent: npt.ArrayLike) -> np.ndarray:
    """Return positive weights summing to one from real-valued coordinates.

    Each coordinate allocates a fraction of the probability mass that remains.
    The final component receives the last remainder. This representation lets
    calibration explore ordinary real numbers without proposing negative
    weights or violating the unit-sum constraint.
    """
    coordinates = np.asarray(latent, dtype=float)
    if coordinates.ndim != 1:
        raise ValueError("Stick-breaking coordinates must form a 1D sequence")
    if not np.all(np.isfinite(coordinates)):
        raise ValueError("Stick-breaking coordinates must be finite")
    if coordinates.size == 0:
        return np.array([1.0], dtype=float)

    weights = np.zeros(coordinates.size + 1, dtype=float)
    remaining = 1.0
    for index, fraction in enumerate(expit(coordinates)):
        weights[index] = remaining * float(fraction)
        remaining -= weights[index]
    weights[-1] = max(0.0, remaining)

    total = float(weights.sum())
    if total <= 0.0:
        raise ValueError("Stick-breaking produced non-positive total mass")
    return weights / total
