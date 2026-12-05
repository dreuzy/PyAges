# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Numerical primitives and independent reference equations.

This module contains no plotting, reporting, filesystem, or timing code.  Its
main purpose is to keep the numerical references independent of the production
PyAges convolution that they assess.  Ages, shifts, scales, and integration
limits are in years; returned concentrations retain the tracer's native unit.

The adaptive reference uses the normalized coordinate
``x = (age - shift) / scale`` and explicit tracer-history breakpoints.  The
regular-grid alternative uses the composite Simpson rule on a fixed age grid.
The immutable response and kernel containers validate and copy their arrays so
later code cannot silently mutate a prepared reference.
"""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.integrate import IntegrationWarning, quad


@dataclass(frozen=True)
class PiecewiseLinearResponse:
    """Immutable piecewise-linear tracer response in age coordinates.

    ``ages`` must be a one-dimensional, finite, strictly increasing vector in
    years.  ``values`` must have the same shape and contain finite tracer
    concentrations.  Inputs are copied and made read-only during construction.
    Calling the object applies :func:`numpy.interp`, including its constant
    endpoint behavior outside the tabulated range.
    """

    ages: np.ndarray
    values: np.ndarray

    def __post_init__(self) -> None:
        ages = np.asarray(self.ages, dtype=float)
        values = np.asarray(self.values, dtype=float)
        if (
            ages.ndim != 1
            or values.shape != ages.shape
            or ages.size < 2
            or np.any(np.diff(ages) <= 0.0)
            or not np.all(np.isfinite(values))
        ):
            raise ValueError("piecewise response requires finite ordered vectors")
        ages = ages.copy()
        values = values.copy()
        ages.setflags(write=False)
        values.setflags(write=False)
        object.__setattr__(self, "ages", ages)
        object.__setattr__(self, "values", values)

    def __call__(self, age: float | np.ndarray) -> float | np.ndarray:
        """Evaluate the independent response interpolation at one or more ages."""

        result = np.interp(age, self.ages, self.values)
        if np.asarray(age).ndim == 0:
            return float(result)
        return np.asarray(result, dtype=float)

    @property
    def maximum_absolute_value(self) -> float:
        """Return the scale used to define absolute quadrature tolerances."""

        return float(np.max(np.abs(self.values)))


@dataclass(frozen=True)
class PreparedSimpsonKernel:
    """Immutable response and Simpson weights prepared on one uniform grid.

    ``ages`` contains ``N + 1`` ordered nodes for an even number ``N`` of
    intervals.  ``weighted_response`` is the tracer response multiplied by
    the composite-Simpson integration weights.  :meth:`convolve` therefore
    needs only the shifted-exponential density and one dot product per
    proposal.  Construction copies both arrays and makes them read-only.
    """

    ages: np.ndarray
    weighted_response: np.ndarray

    def __post_init__(self) -> None:
        ages = np.asarray(self.ages, dtype=float).copy()
        weighted_response = np.asarray(self.weighted_response, dtype=float).copy()
        if (
            ages.ndim != 1
            or ages.size < 3
            or (ages.size - 1) % 2
            or weighted_response.shape != ages.shape
            or np.any(np.diff(ages) <= 0.0)
            or not np.all(np.isfinite(weighted_response))
        ):
            raise ValueError("prepared Simpson vectors must be finite and compatible")
        ages.setflags(write=False)
        weighted_response.setflags(write=False)
        object.__setattr__(self, "ages", ages)
        object.__setattr__(self, "weighted_response", weighted_response)

    @property
    def intervals(self) -> int:
        """Return the number of uniform Simpson subintervals."""

        return int(self.ages.size - 1)

    def convolve(self, *, scale: float, shift: float) -> float:
        """Evaluate one shifted-exponential proposal on the prepared grid.

        Parameters are in years.  ``scale`` is the exponential component's
        mean ``mu`` and ``shift`` is the lower support bound.  The result is a
        concentration in the same unit as the prepared response.
        """

        density = shifted_exponential_pdf(self.ages, scale=scale, shift=shift)
        return float(np.dot(self.weighted_response, density))


def shifted_exponential_pdf(
    ages: np.ndarray,
    *,
    scale: float,
    shift: np.ndarray | float,
) -> np.ndarray:
    """Return the shifted-exponential probability density on ``ages``.

    Broadcasting between ``ages`` and ``shift`` is supported.  Density is
    exactly zero below ``shift`` and equals
    ``exp(-(age-shift)/scale) / scale`` on the support.  All three arguments
    are expressed in years; the returned density has units of inverse years.
    """

    ages_array = np.asarray(ages, dtype=float)
    shift_array = np.asarray(shift, dtype=float)
    offset = ages_array - shift_array
    supported = offset >= 0.0
    reduced = np.maximum(offset, 0.0) / scale
    return supported * np.exp(-reduced) / scale


def affine_exact_expectation(
    shifts: np.ndarray,
    *,
    scale: float,
    upper_age: float,
    intercept: float,
    slope: float,
) -> np.ndarray:
    """Return the exact finite-window expectation of an affine response.

    The integrated response is ``intercept + slope * age`` over
    ``[shift, upper_age]`` under the shifted-exponential density.  Truncation
    at ``upper_age`` is part of the formula: omitted probability mass is not
    renormalized.  One value is returned for each element of ``shifts``.
    """

    shifts_array = np.asarray(shifts, dtype=float)
    z = np.maximum((upper_age - shifts_array) / scale, 0.0)
    exponential = np.exp(-z)
    mass = -np.expm1(-z)
    partial_moment = shifts_array * mass + scale * (1.0 - exponential * (1.0 + z))
    return intercept * mass + slope * partial_moment


def composite_simpson_sweep(
    ages: np.ndarray,
    response: np.ndarray,
    shifts: np.ndarray,
    *,
    scale: float,
) -> np.ndarray:
    """Evaluate many shifts with a fixed uniform composite-Simpson rule.

    ``ages`` and ``response`` are one-dimensional node vectors; ``ages`` must
    define a uniform grid with an even number of intervals.  ``shifts`` may
    contain any number of support origins, all evaluated at the same positive
    ``scale``.  The returned vector follows the order of ``shifts``.
    """

    ages_array = np.asarray(ages, dtype=float)
    response_array = np.asarray(response, dtype=float)
    shifts_array = np.asarray(shifts, dtype=float)
    intervals = ages_array.size - 1
    if intervals <= 0 or intervals % 2:
        raise ValueError("composite Simpson integration needs an even interval count")
    widths = np.diff(ages_array)
    if not np.allclose(widths, widths[0], rtol=1.0e-12, atol=1.0e-14):
        raise ValueError("composite Simpson integration needs a uniform grid")
    weights = np.ones(ages_array.size, dtype=float)
    weights[1:-1:2] = 4.0
    weights[2:-1:2] = 2.0
    weights *= widths[0] / 3.0
    density = shifted_exponential_pdf(
        ages_array[None, :],
        scale=scale,
        shift=shifts_array[:, None],
    )
    return (density * response_array[None, :]) @ weights


def prepare_simpson_kernel(
    tracer: Any,
    *,
    date: float,
    upper_age: float,
    intervals: int,
) -> PreparedSimpsonKernel:
    """Sample a tracer and prepare a reusable regular-grid Simpson kernel.

    The grid spans ``[0, upper_age]`` at the supplied observation ``date``.
    ``intervals`` must be positive and even.  Tracer history evaluation and
    Simpson weights are paid once here; subsequent proposals use
    :meth:`PreparedSimpsonKernel.convolve`.
    """

    if intervals <= 0 or intervals % 2:
        raise ValueError("composite Simpson integration needs even intervals")
    ages = np.linspace(0.0, upper_age, intervals + 1)
    response = np.asarray(tracer.get_concentration(date - ages, ages), dtype=float)
    weights = np.ones(ages.size, dtype=float)
    weights[1:-1:2] = 4.0
    weights[2:-1:2] = 2.0
    weights *= (upper_age / intervals) / 3.0
    return PreparedSimpsonKernel(ages=ages, weighted_response=response * weights)


def tracer_response_curve(tracer: Any, date: float) -> PiecewiseLinearResponse:
    """Build an age-space response from a tracer's public chronology knots.

    Calendar chronology dates are converted to ages relative to ``date``.
    Duplicate and out-of-window knots are removed, the endpoints ``0`` and
    ``date - tracer.datemin`` are inserted, and concentrations are evaluated
    through the tracer's public API.  A missing public chronology is rejected
    because the adaptive reference needs known interpolation breakpoints.
    """

    upper_age = float(date - tracer.datemin)
    dates = tracer.convolution_dates
    if dates is None:
        raise ValueError("the CFC benchmark requires public chronology dates")
    ages = date - np.asarray(dates, dtype=float).reshape(-1)
    ages = ages[np.isfinite(ages) & (ages > 0.0) & (ages < upper_age)]
    ages = np.unique(np.concatenate(([0.0, upper_age], ages)))
    values = np.asarray(
        tracer.get_concentration(date - ages, ages),
        dtype=float,
    )
    return PiecewiseLinearResponse(ages=ages, values=values)


def adaptive_expectation(
    response: PiecewiseLinearResponse,
    *,
    upper_age: float,
    scale: float,
    shift: float,
    relative_tolerance: float,
    absolute_tolerance: float,
    tail_probability: float,
) -> tuple[float, int, float]:
    r"""Integrate in ``x=(age-shift)/scale`` using adaptive Gauss--Kronrod.

    In normalized coordinates the shifted-exponential density becomes
    ``exp(-x)``.  Chronicle knots are supplied as breakpoints, so the reference
    does not need to discover tracer interpolation corners.  The integral is
    cut where the remaining exponential mass is ``tail_probability``; the
    returned third value bounds the omitted concentration contribution.

    Returns a triple ``(concentration, evaluation_count, tail_bound)``.
    ``evaluation_count`` is SciPy's number of scalar integrand calls.
    ``tail_bound`` is an absolute concentration bound obtained from the
    response maximum and the discarded exponential mass; it is zero when the
    physical integration window ends before the configured tail cutoff.
    """

    maximum_x = max((upper_age - shift) / scale, 0.0)
    if maximum_x == 0.0:
        return 0.0, 0, 0.0
    tail_x = -math.log(tail_probability)
    integration_x = min(maximum_x, tail_x)
    breakpoints = (response.ages - shift) / scale
    breakpoints = breakpoints[(breakpoints > 0.0) & (breakpoints < integration_x)]

    def integrand(x: float) -> float:
        return float(response(shift + scale * x)) * math.exp(-x)

    with warnings.catch_warnings():
        warnings.simplefilter("error", IntegrationWarning)
        value, _, information = quad(
            integrand,
            0.0,
            integration_x,
            points=breakpoints,
            epsrel=relative_tolerance,
            epsabs=absolute_tolerance,
            limit=max(100, 2 * len(breakpoints) + 50),
            full_output=1,
        )[:3]
    omitted_mass = max(math.exp(-integration_x) - math.exp(-maximum_x), 0.0)
    tail_bound = response.maximum_absolute_value * omitted_mass
    return float(value), int(information["neval"]), tail_bound


def _set_shifted_parameters(model: Any, scale: float, shift: float) -> None:
    """Set parameters by name while preserving the model's declared ordering."""

    values = {"mu": float(scale), "shift": float(shift)}
    model.set_param_from_array([values[name] for name in model.get_param_names()])


def _relative_error(values: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Return relative errors with a scale-safe denominator."""

    denominator = np.maximum(np.abs(reference), np.finfo(float).tiny)
    return (values - reference) / denominator


def _method_rows(
    *,
    case: str,
    scale: float,
    shifts: np.ndarray,
    method: str,
    values: np.ndarray,
    reference: np.ndarray,
) -> list[dict[str, float | str]]:
    """Return the canonical long-form accuracy rows for one method.

    Each shift produces the columns ``case``, ``scale_years``,
    ``shift_years``, ``method``, ``concentration``,
    ``reference_concentration``, ``absolute_error``, and ``relative_error``.
    This shared builder keeps the analytic and CFC-11 CSV schemas identical.
    """

    errors = values - reference
    relative = _relative_error(values, reference)
    return [
        {
            "case": case,
            "scale_years": scale,
            "shift_years": float(shift),
            "method": method,
            "concentration": float(value),
            "reference_concentration": float(want),
            "absolute_error": float(error),
            "relative_error": float(rel_error),
        }
        for shift, value, want, error, rel_error in zip(
            shifts,
            values,
            reference,
            errors,
            relative,
            strict=True,
        )
    ]
