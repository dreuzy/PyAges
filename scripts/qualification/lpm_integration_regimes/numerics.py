# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Numerical references shared by the multi-distribution study."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.integrate import quad


@dataclass(frozen=True)
class PiecewiseLinearResponse:
    """Immutable tracer response sampled at its interpolation knots."""

    ages: np.ndarray
    values: np.ndarray

    def __post_init__(self) -> None:
        """Validate and normalize the piecewise-linear response arrays."""
        ages = np.asarray(self.ages, dtype=float).copy()
        values = np.asarray(self.values, dtype=float).copy()
        if (
            ages.ndim != 1
            or ages.size < 2
            or values.shape != ages.shape
            or not np.all(np.isfinite(ages))
            or not np.all(np.isfinite(values))
            or np.any(np.diff(ages) <= 0.0)
        ):
            raise ValueError("piecewise response requires finite ordered vectors")
        ages.setflags(write=False)
        values.setflags(write=False)
        object.__setattr__(self, "ages", ages)
        object.__setattr__(self, "values", values)

    def __call__(self, age: float | np.ndarray) -> float | np.ndarray:
        """Interpolate the response at one or more ages."""
        result = np.interp(age, self.ages, self.values)
        if np.asarray(age).ndim == 0:
            return float(result)
        return np.asarray(result, dtype=float)

    @property
    def upper_age(self) -> float:
        """Return the upper age represented by the response grid."""
        return float(self.ages[-1])


@dataclass(frozen=True)
class FixedMidpointKernel:
    """Three response vectors prepared on one uniform midpoint grid."""

    ages: np.ndarray
    constant_weights: np.ndarray
    affine_weights: np.ndarray
    tracer_weights: np.ndarray

    @property
    def intervals(self) -> int:
        """Return the number of fixed midpoint intervals."""
        return int(self.ages.size)

    def expectations(self, density: np.ndarray) -> dict[str, float]:
        """Integrate density mass, response, and first moment on the grid."""
        values = np.asarray(density, dtype=float)
        if values.shape != self.ages.shape or not np.all(np.isfinite(values)):
            raise ValueError("fixed-grid density must be finite and match the grid")
        return {
            "constant": float(np.dot(self.constant_weights, values)),
            "affine": float(np.dot(self.affine_weights, values)),
            "cfc11": float(np.dot(self.tracer_weights, values)),
        }


def tracer_response_curve(tracer: Any, date: float) -> PiecewiseLinearResponse:
    """Convert a public tracer chronology into increasing age coordinates."""
    upper_age = float(date - tracer.datemin)
    dates = tracer.convolution_dates
    if dates is None:
        raise ValueError("the regime study needs public tracer chronology knots")
    ages = date - np.asarray(dates, dtype=float).reshape(-1)
    ages = ages[np.isfinite(ages) & (ages > 0.0) & (ages < upper_age)]
    ages = np.unique(np.concatenate(([0.0, upper_age], ages)))
    values = np.asarray(tracer.get_concentration(date - ages, ages), dtype=float)
    return PiecewiseLinearResponse(ages=ages, values=values)


def prepare_midpoint_kernel(
    response: PiecewiseLinearResponse,
    intervals: int,
) -> FixedMidpointKernel:
    """Prepare constant, affine, and tracer weights on a regular age grid."""
    if intervals < 1:
        raise ValueError("midpoint grid needs at least one interval")
    spacing = response.upper_age / intervals
    ages = (np.arange(intervals, dtype=float) + 0.5) * spacing
    constant = np.full(intervals, spacing, dtype=float)
    affine = spacing * (1.0 + ages / response.upper_age)
    tracer = spacing * np.asarray(response(ages), dtype=float)
    for array in (ages, constant, affine, tracer):
        array.setflags(write=False)
    return FixedMidpointKernel(ages, constant, affine, tracer)


def exact_piecewise_expectations(
    model: Any,
    response: PiecewiseLinearResponse,
) -> dict[str, float]:
    """Integrate three responses from exact CDF and partial-moment increments."""
    cdf, moment = model.cdf_and_partial_first_moment(response.ages)
    cdf = np.asarray(cdf, dtype=float)
    moment = np.asarray(moment, dtype=float)
    mass = np.diff(cdf)
    first = np.diff(moment)
    widths = np.diff(response.ages)
    slopes = np.diff(response.values) / widths
    intercepts = response.values[:-1] - slopes * response.ages[:-1]
    result = {
        "constant": float(cdf[-1] - cdf[0]),
        "affine": float(
            cdf[-1] - cdf[0] + (moment[-1] - moment[0]) / response.upper_age
        ),
        "cfc11": float(np.dot(intercepts, mass) + np.dot(slopes, first)),
    }
    if not all(np.isfinite(value) for value in result.values()):
        raise ValueError(f"non-finite exact expectations for {model.name}")
    return result


def relative_error(value: float, reference: float) -> float:
    """Return a stable absolute relative error for non-zero expectations."""
    return abs(value - reference) / max(abs(reference), 1.0e-12)


_INTERIOR_BREAK_PROBABILITIES = np.array(
    [
        1.0e-6,
        1.0e-4,
        1.0e-3,
        1.0e-2,
        5.0e-2,
        0.25,
        0.5,
        0.75,
        0.95,
        0.99,
        0.999,
        0.9999,
        0.999999,
    ],
    dtype=float,
)


def _independent_scalar_pdf(model: Any) -> Any:  # noqa: C901
    """Build a low-overhead scalar PDF independently from model.pdf.

    Adaptive quadrature calls its integrand hundreds of times. Calling a
    general ``scipy.stats`` wrapper at every scalar point would benchmark that
    wrapper rather than the integration strategy. These direct equations keep
    the adaptive reference independent while avoiding that artefact.
    """
    name = str(model.name)
    p = {key: float(value) for key, value in model.p.items()}
    sqrt_two_pi = math.sqrt(2.0 * math.pi)

    if name in {"exp", "exp_shifted"}:
        scale = p["mu"]
        shift = p.get("shift", 0.0)

        def exponential(age: float) -> float:
            return 0.0 if age < shift else math.exp(-(age - shift) / scale) / scale

        return exponential

    if name == "gamma":
        shape = p["k"]
        scale = p["scale"]
        normalization = math.lgamma(shape) + shape * math.log(scale)

        def gamma_pdf(age: float) -> float:
            if age <= 0.0:
                return (
                    0.0 if shape > 1.0 else (1.0 / scale if shape == 1.0 else math.inf)
                )
            return math.exp((shape - 1.0) * math.log(age) - age / scale - normalization)

        return gamma_pdf

    if name == "weibull":
        shape = p["k"]
        scale = p["lambda"]

        def weibull_pdf(age: float) -> float:
            if age <= 0.0:
                return (
                    0.0 if shape > 1.0 else (1.0 / scale if shape == 1.0 else math.inf)
                )
            reduced = age / scale
            return (
                shape / scale * reduced ** (shape - 1.0) * math.exp(-(reduced**shape))
            )

        return weibull_pdf

    if name == "lognormal":
        mean = p["mu"]
        std = p["sigma"]
        log_variance = math.log1p((std / mean) ** 2)
        shape = math.sqrt(log_variance)
        median_scale = mean / math.exp(0.5 * log_variance)

        def lognormal_pdf(age: float) -> float:
            if age <= 0.0:
                return 0.0
            z = math.log(age / median_scale) / shape
            return math.exp(-0.5 * z * z) / (age * shape * sqrt_two_pi)

        return lognormal_pdf

    if name in {"ig", "ig_shifted"}:
        mean = p["mu"]
        std = p["sigma"]
        shift = p.get("shift", 0.0)
        shape_parameter = mean**3 / std**2

        def inverse_gaussian_pdf(age: float) -> float:
            component_age = age - shift
            if component_age <= 0.0:
                return 0.0
            exponent = (
                -shape_parameter
                * (component_age - mean) ** 2
                / (2.0 * mean**2 * component_age)
            )
            return math.sqrt(
                shape_parameter / (2.0 * math.pi * component_age**3)
            ) * math.exp(exponent)

        return inverse_gaussian_pdf

    if name == "uniform":
        lower = p["tmin"]
        upper = lower + p["delta"]
        density = 1.0 / p["delta"]

        def uniform_pdf(age: float) -> float:
            return density if lower <= age <= upper else 0.0

        return uniform_pdf

    if name == "beta_bounded":
        alpha = p["alpha"]
        beta = p["beta"]
        lower = p["tmin"]
        width = p["delta"]
        log_normalization = (
            math.lgamma(alpha) + math.lgamma(beta) - math.lgamma(alpha + beta)
        )

        def beta_pdf(age: float) -> float:
            reduced = (age - lower) / width
            if reduced < 0.0 or reduced > 1.0:
                return 0.0
            if reduced == 0.0:
                return (
                    math.inf
                    if alpha < 1.0
                    else (0.0 if alpha > 1.0 else math.exp(-log_normalization) / width)
                )
            if reduced == 1.0:
                return (
                    math.inf
                    if beta < 1.0
                    else (0.0 if beta > 1.0 else math.exp(-log_normalization) / width)
                )
            return (
                math.exp(
                    (alpha - 1.0) * math.log(reduced)
                    + (beta - 1.0) * math.log1p(-reduced)
                    - log_normalization
                )
                / width
            )

        return beta_pdf

    if name == "pem":
        tau = p["tau_aq"]
        lower = tau * math.log(p["n1"])
        upper = tau * math.log(p["n1"] + p["n_delta"])
        normalization = -math.expm1(-(upper - lower) / tau)

        def pem_pdf(age: float) -> float:
            if age < lower or age > upper:
                return 0.0
            return math.exp(-(age - lower) / tau) / (tau * normalization)

        return pem_pdf

    if name == "generalized_gamma":
        alpha = p["alpha"]
        power = p["power"]
        scale = p["scale"]
        log_normalization = math.lgamma(alpha) + math.log(scale)

        def generalized_gamma_pdf(age: float) -> float:
            if age <= 0.0:
                exponent = power * alpha - 1.0
                return (
                    0.0
                    if exponent > 0.0
                    else (
                        power / scale / math.gamma(alpha)
                        if exponent == 0.0
                        else math.inf
                    )
                )
            reduced = age / scale
            powered = reduced**power
            return math.exp(
                math.log(power)
                + (power * alpha - 1.0) * math.log(reduced)
                - powered
                - log_normalization
            )

        return generalized_gamma_pdf

    if name == "lomax_truncated":
        shape = p["shape"]
        scale = p["scale"]
        maximum = p["max_age"]
        normalization = -math.expm1(-shape * math.log1p(maximum / scale))

        def lomax_pdf(age: float) -> float:
            if age < 0.0 or age > maximum:
                return 0.0
            return shape / scale * (1.0 + age / scale) ** (-shape - 1.0) / normalization

        return lomax_pdf

    raise ValueError(f"no independent scalar PDF for continuous LPM {name!r}")


def adaptive_expectation(
    model: Any,
    response: PiecewiseLinearResponse,
    *,
    relative_tolerance: float,
    absolute_tolerance: float,
    tail_probability: float,
) -> tuple[float, int, float]:
    """Integrate PDF times tracer response with adaptive Gauss--Kronrod.

    The tracer knots and distribution quantiles are supplied as breakpoints.
    This gives narrow and bounded distributions a fair adaptive calculation
    instead of asking the integrator to discover a very small support blindly.
    """
    scalar_pdf = _independent_scalar_pdf(model)
    probabilities = np.unique(
        np.concatenate(
            (
                np.array([tail_probability]),
                _INTERIOR_BREAK_PROBABILITIES,
                np.array([1.0 - tail_probability]),
            )
        )
    )
    probabilities = probabilities[
        (probabilities >= tail_probability) & (probabilities <= 1.0 - tail_probability)
    ]
    quantiles = np.asarray(
        model.cdf_inv(probabilities),
        dtype=float,
    )
    lower = max(0.0, float(quantiles[0]))
    upper = min(response.upper_age, float(quantiles[-1]))
    if not np.isfinite(lower) or not np.isfinite(upper) or upper <= lower:
        return 0.0, 0, 0.0
    if model.name in {"gamma", "weibull", "generalized_gamma"}:
        if model.name == "gamma":
            alpha = float(model.p["k"])
            power = 1.0
            scale = float(model.p["scale"])
        elif model.name == "weibull":
            alpha = 1.0
            power = float(model.p["k"])
            scale = float(model.p["lambda"])
        else:
            alpha = float(model.p["alpha"])
            power = float(model.p["power"])
            scale = float(model.p["scale"])
        exponent = alpha * power

        def transformed_coordinate(age: np.ndarray | float) -> np.ndarray | float:
            return np.power(np.asarray(age, dtype=float) / scale, exponent)

        lower_coordinate = float(transformed_coordinate(lower))
        upper_coordinate = float(transformed_coordinate(upper))
        age_points = np.unique(np.concatenate((response.ages[1:-1], quantiles[1:-1])))
        age_points = age_points[(age_points > lower) & (age_points < upper)]
        transformed_points = np.asarray(transformed_coordinate(age_points), dtype=float)
        normalization = math.gamma(alpha) * alpha

        def generalized_gamma_integrand(coordinate: float) -> float:
            powered = coordinate ** (1.0 / alpha)
            age = scale * coordinate ** (1.0 / exponent)
            return float(response(age)) * math.exp(-powered) / normalization

        quadrature = quad(
            generalized_gamma_integrand,
            lower_coordinate,
            upper_coordinate,
            epsrel=relative_tolerance,
            epsabs=absolute_tolerance,
            points=transformed_points,
            limit=max(250, 4 * (len(transformed_points) + 1)),
            full_output=1,
        )
        result, error, info = quadrature[:3]
        return float(result), int(info["neval"]), float(error)
    midpoint = 0.5 * (lower + upper)
    half_width = 0.5 * (upper - lower)
    age_points = np.unique(np.concatenate((response.ages[1:-1], quantiles[1:-1])))
    edge_guard = 64.0 * np.finfo(float).eps * max(1.0, abs(lower), abs(upper))
    age_points = age_points[
        (age_points > lower + edge_guard) & (age_points < upper - edge_guard)
    ]
    transformed_points = np.arcsin(
        np.clip((age_points - midpoint) / half_width, -1.0, 1.0)
    )

    def transformed_integrand(angle: float) -> float:
        cosine = math.cos(angle)
        age = midpoint + half_width * math.sin(angle)
        if age <= lower + edge_guard:
            age = lower + edge_guard
        elif age >= upper - edge_guard:
            age = upper - edge_guard
        scalar_age = float(age)
        return (
            float(response(scalar_age)) * scalar_pdf(scalar_age) * half_width * cosine
        )

    quadrature = quad(
        transformed_integrand,
        -0.5 * math.pi,
        0.5 * math.pi,
        epsrel=relative_tolerance,
        epsabs=absolute_tolerance,
        points=transformed_points,
        limit=max(250, 4 * (len(transformed_points) + 1)),
        full_output=1,
    )
    result, error, info = quadrature[:3]
    return float(result), int(info["neval"]), float(error)


def describe_case(
    case: Any,
    model: Any,
    response: PiecewiseLinearResponse,
) -> dict[str, Any]:
    """Return physical width, window mass, and parameter metadata for one case."""
    probabilities = np.array([0.01, 0.05, 0.5, 0.95, 0.99], dtype=float)
    quantiles = np.asarray(model.cdf_inv(probabilities), dtype=float)
    mean = float(model.mean())
    std = float(model.std())
    q01, q05, q50, q95, q99 = quantiles.tolist()
    central90 = q95 - q05
    return {
        "case_id": case.case_id,
        "model": case.model,
        "regime": case.regime,
        "category": case.category,
        "phase_rule": case.phase_rule,
        "parameters_json": json.dumps(case.parameter_mapping(), sort_keys=True),
        "mean_years": mean,
        "std_years": std,
        "coefficient_of_variation": std / mean if mean > 0.0 else np.nan,
        "q01_years": q01,
        "q05_years": q05,
        "median_years": q50,
        "q95_years": q95,
        "q99_years": q99,
        "central_90_width_years": central90,
        "window_to_central_90_width_ratio": (
            response.upper_age / central90 if central90 > 0.0 else np.inf
        ),
        "mass_in_tracer_window": float(model.cdf(response.upper_age) - model.cdf(0.0)),
        "note": case.note,
    }
