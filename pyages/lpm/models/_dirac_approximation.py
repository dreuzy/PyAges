# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file builds finite plotting curves for LPMs made of exact age spikes.
# Given a time grid, spike locations, weights, and a display width, it returns
# a normalized interpolation that ordinary PDF tools can sample. Scientific
# convolution still evaluates the original point masses directly.

"""Draw visible peaks for models whose water has one or two exact ages.

A Dirac LPM places a water fraction at an infinitely narrow age. That is a
well-defined probability model but cannot be drawn as an ordinary finite-height
PDF curve. These helpers replace each exact-age mass by a narrow rectangle for
plots and generic curve-sampling tools.

This replacement is visual only. Tracer convolution always uses the original
exact ages and fractions, never the widened drawing approximation.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy import interpolate


def build_normalized_linear_pdf(
    grid: npt.ArrayLike, density: npt.ArrayLike
) -> Callable[[npt.ArrayLike], npt.NDArray[np.float64]]:
    """Turn sampled display heights into a continuous curve with total area one.

    A probability-density plot should cover total area one. This helper joins
    neighboring sample heights by straight lines, sets the curve to zero outside
    the supplied age range, and rescales its area when necessary.

    Parameters
    ----------
    grid
        One-dimensional, finite, strictly increasing sample coordinates.
    density
        One-dimensional, finite, non-negative density samples with the same
        shape as ``grid``.

    Returns
    -------
    callable
        Linear interpolator. Values outside the sampled grid are zero. If all
        density samples are zero, the returned interpolator is identically
        zero instead of being normalized.

    Raises
    ------
    ValueError
        If the arrays do not satisfy the documented shape, finiteness,
        ordering, or non-negativity requirements.

    Notes
    -----
    Normalization uses the trapezoidal rule because that is the exact integral
    of the piecewise-linear interpolant, including when ``grid`` is nonuniform.
    """
    coordinates = np.asarray(grid, dtype=float)
    samples = np.asarray(density, dtype=float)

    if coordinates.ndim != 1 or coordinates.size < 2:
        raise ValueError("grid must be a one-dimensional array with at least 2 values")
    if samples.ndim != 1 or samples.shape != coordinates.shape:
        raise ValueError("density must be one-dimensional and match grid's shape")
    if not np.all(np.isfinite(coordinates)):
        raise ValueError("grid values must be finite")
    if not np.all(np.diff(coordinates) > 0.0):
        raise ValueError("grid values must be strictly increasing")
    if not np.all(np.isfinite(samples)):
        raise ValueError("density values must be finite")
    if np.any(samples < 0.0):
        raise ValueError("density values must be non-negative")

    area = float(np.trapezoid(samples, coordinates))
    normalized = samples / area if area > 0.0 else samples
    return interpolate.interp1d(
        coordinates,
        normalized,
        kind="linear",
        bounds_error=False,
        fill_value=0.0,
        assume_sorted=True,
    )


def rectangular_dirac_approximation(
    times: npt.ArrayLike, *, center: float = 1.0, width: float = 1.0
) -> npt.NDArray[np.float64]:
    """Replace one infinitely narrow exact-age mass by a visible rectangle.

    The returned pulse has height ``1 / width`` on the closed interval
    ``[center - width / 2, center + width / 2]`` and is zero elsewhere. Its
    sampled or interpolated integral is normalized separately by
    :func:`build_normalized_linear_pdf`.

    Parameters
    ----------
    times
        Finite coordinates at which to sample the pulse.
    center
        Finite center of the pulse.
    width
        Finite, strictly positive pulse width.

    Returns
    -------
    numpy.ndarray
        Floating-point pulse samples with the same shape as ``times``.

    Raises
    ------
    ValueError
        If a coordinate or scalar parameter is non-finite, or if ``width`` is
        not strictly positive.
    """
    coordinates = np.asarray(times, dtype=float)
    center_value = float(center)
    width_value = float(width)

    if not np.all(np.isfinite(coordinates)):
        raise ValueError("times values must be finite")
    if not np.isfinite(center_value):
        raise ValueError("center must be finite")
    if not np.isfinite(width_value) or width_value <= 0.0:
        raise ValueError("width must be finite and strictly positive")

    half_width = width_value / 2.0
    inside = (coordinates >= center_value - half_width) & (
        coordinates <= center_value + half_width
    )
    return inside.astype(float) / width_value


def build_regularized_dirac_pdf(
    grid: npt.ArrayLike,
    *,
    centers: npt.ArrayLike,
    weights: npt.ArrayLike,
    width: float,
) -> Callable[[npt.ArrayLike], npt.NDArray[np.float64]]:
    """Build a plotting curve for one or more weighted exact water ages.

    Parameters
    ----------
    grid
        Coordinates used for the finite-width approximation.
    centers
        Center age of each exact Dirac mass.
    weights
        Finite, non-negative mass associated with each center. The weights do
        not need to sum to one because the sampled result is normalized.
    width
        Common finite width used to visualize every exact mass.

    Returns
    -------
    callable
        Zero-extended, normalized, piecewise-linear PDF approximation.

    Notes
    -----
    This helper is for generic ``pdf()`` sampling and visualization. Exact
    Dirac convolution does not use the returned approximation.
    """
    center_values = np.asarray(centers, dtype=float)
    weight_values = np.asarray(weights, dtype=float)
    if center_values.ndim != 1 or center_values.size == 0:
        raise ValueError("centers must be a non-empty one-dimensional array")
    if weight_values.ndim != 1 or weight_values.shape != center_values.shape:
        raise ValueError("weights must be one-dimensional and match centers")
    if not np.all(np.isfinite(center_values)):
        raise ValueError("centers must be finite")
    if not np.all(np.isfinite(weight_values)) or np.any(weight_values < 0.0):
        raise ValueError("weights must be finite and non-negative")
    if float(weight_values.sum()) <= 0.0:
        raise ValueError("weights must contain positive total mass")

    coordinates = np.asarray(grid, dtype=float)
    density = np.zeros_like(coordinates, dtype=float)
    for center, weight in zip(center_values, weight_values, strict=True):
        density += weight * rectangular_dirac_approximation(
            coordinates,
            center=float(center),
            width=width,
        )
    return build_normalized_linear_pdf(coordinates, density)
