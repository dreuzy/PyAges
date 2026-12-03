# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Benchmark shifted-exponential convolution accuracy, smoothness, and cost.

The experiment isolates the numerical claim made for the CDF--partial-first-
moment convolution.  It compares the production PyAges operator with:

* an adaptive quadrature in normalized exponential coordinates; and
* composite Simpson rules on fixed, uniformly spaced age grids.

Two cases are generated.  An affine synthetic tracer has a closed-form answer
and exposes grid-phase aliasing without any tracer interpolation uncertainty.
The CFC-11 case then repeats the comparison with a distributed tracer shipped
with PyAges.  The generated report deliberately separates one-time grid
preparation, repeated forward evaluations, accuracy, and prediction smoothness.

Implementation map
------------------
The file remains the stable executable entry point for the release-candidate
qualification. Its sections follow the experiment from numerical primitives,
through case generation and timing, to figures, reporting, provenance, and CLI
orchestration. The smaller ``independent_shifted_exponential_grid`` module is
the equation-level cross-check; it intentionally imports no PyAges code.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import time
import warnings
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import median
from typing import Any

import matplotlib
import numpy as np
import pandas as pd
import scipy
from scipy.integrate import IntegrationWarning, quad

matplotlib.use("Agg", force=True)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402

from pyages.convolution import Convolution, ConvolutionTracers  # noqa: E402
from pyages.lpm import build_lpm  # noqa: E402
from pyages.tracer import build_tracer  # noqa: E402
from pyages.tracer.simple_tracers import SyntheticTracer  # noqa: E402
from scripts.common.publication_plotting import (  # noqa: E402
    PUBLICATION_RC,
    mm_to_in,
    save_pdf_png,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "results" / "shifted_exponential_discretization"
SIMPSON_CONVERGENCE_INTERVALS = (
    200,
    300,
    450,
    676,
    1000,
    1500,
    2250,
    3376,
    5000,
    7500,
    11250,
    16876,
    25000,
    37500,
    56250,
    84376,
    125000,
    187500,
    281250,
    421876,
    625000,
    937500,
    1406250,
    2109376,
    3125000,
    4687500,
    5000000,
)


# Experiment configuration and reusable numerical primitives


@dataclass(frozen=True)
class ExperimentConfig:
    """Numerical design of the targeted shifted-exponential benchmark."""

    observation_date: float = 2010.0
    shift_min: float = 20.0
    shift_max: float = 25.0
    shift_count: int = 501
    scales: tuple[float, ...] = (0.02, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0)
    figure_focus_scale: float = 0.1
    regular_intervals: tuple[int, ...] = (200, 1000)
    simpson_convergence_intervals: tuple[int, ...] = SIMPSON_CONVERGENCE_INTERVALS
    simpson_phase_count: int = 257
    simpson_anchor_count: int = 21
    simpson_cost_probe_intervals: int = 1_000_000
    simpson_cost_probe_shift_count: int = 9
    simpson_cost_probe_repeat: int = 3
    simpson_target_relative_errors: tuple[float, ...] = (
        1.0e-2,
        1.0e-3,
        1.0e-4,
        1.0e-10,
    )
    affine_upper_age: float = 100.0
    affine_intercept: float = 2.0
    affine_slope: float = 0.01
    adaptive_relative_tolerance: float = 1.0e-10
    adaptive_absolute_tolerance: float = 1.0e-10
    adaptive_tail_probability: float = 1.0e-14
    timing_shift_count: int = 101
    timing_repeat: int = 5
    pyages_timing_batch: int = 5
    adaptive_timing_batch: int = 1
    simpson_timing_batch: int = 100
    pyages_hot_path_evaluation_count: int = 500
    pyages_hot_path_repeat: int = 3
    time_curve_date_min: float = 1980.0
    time_curve_date_max: float = 2025.0
    time_curve_date_count: int = 181
    time_curve_scale: float = 0.1
    time_curve_shift: float = 20.17
    comparison_campaign_proposals: int = 44_343_000
    figure_dpi: int = 600

    @classmethod
    def quick(cls) -> ExperimentConfig:
        """Return a small deterministic configuration for contract tests."""

        return cls(
            shift_max=20.8,
            shift_count=41,
            scales=(0.1, 0.5),
            regular_intervals=(40, 100),
            simpson_convergence_intervals=(40, 100, 200),
            simpson_phase_count=5,
            simpson_anchor_count=3,
            simpson_cost_probe_intervals=200,
            simpson_cost_probe_shift_count=3,
            simpson_cost_probe_repeat=1,
            timing_shift_count=5,
            timing_repeat=1,
            pyages_timing_batch=1,
            simpson_timing_batch=2,
            pyages_hot_path_evaluation_count=5,
            pyages_hot_path_repeat=1,
            time_curve_date_min=2008.0,
            time_curve_date_max=2012.0,
            time_curve_date_count=9,
            figure_dpi=120,
        )

    def validate(self) -> None:  # noqa: C901
        """Reject configurations that cannot define the comparison."""

        if self.shift_count < 3 or self.timing_shift_count < 2:
            raise ValueError("shift counts must provide at least two intervals")
        if not self.shift_min < self.shift_max:
            raise ValueError("shift_min must be smaller than shift_max")
        if not self.scales or any(scale <= 0.0 for scale in self.scales):
            raise ValueError("all exponential scales must be positive")
        if self.figure_focus_scale not in self.scales:
            raise ValueError("figure_focus_scale must be one of the tested scales")
        if not self.regular_intervals or any(
            count <= 0 or count % 2 for count in self.regular_intervals
        ):
            raise ValueError("regular interval counts must be positive and even")
        if not self.simpson_convergence_intervals or any(
            count <= 0 or count % 2 for count in self.simpson_convergence_intervals
        ):
            raise ValueError("Simpson convergence intervals must be positive and even")
        if self.simpson_phase_count < 3 or self.simpson_anchor_count < 2:
            raise ValueError("Simpson convergence needs multiple phases and anchors")
        if (
            self.simpson_cost_probe_intervals <= 0
            or self.simpson_cost_probe_intervals % 2
            or self.simpson_cost_probe_shift_count < 2
            or self.simpson_cost_probe_repeat <= 0
        ):
            raise ValueError("Simpson cost probe settings are invalid")
        if not self.simpson_target_relative_errors or any(
            tolerance <= 0.0 for tolerance in self.simpson_target_relative_errors
        ):
            raise ValueError("Simpson target errors must be positive")
        if self.timing_repeat <= 0 or any(
            value <= 0
            for value in (
                self.pyages_timing_batch,
                self.adaptive_timing_batch,
                self.simpson_timing_batch,
            )
        ):
            raise ValueError("timing repeats and batches must be positive")
        if (
            self.pyages_hot_path_evaluation_count < 2
            or self.pyages_hot_path_repeat <= 0
        ):
            raise ValueError("PyAges hot-path timing settings are invalid")
        if (
            not self.time_curve_date_min < self.time_curve_date_max
            or self.time_curve_date_count < 3
            or self.time_curve_scale <= 0.0
            or self.time_curve_shift < 0.0
        ):
            raise ValueError("CFC time-curve settings are invalid")
        if self.comparison_campaign_proposals <= 0:
            raise ValueError("comparison campaign proposal count must be positive")
        if not 0.0 < self.adaptive_tail_probability < 1.0:
            raise ValueError("adaptive_tail_probability must lie in (0, 1)")


@dataclass(frozen=True)
class PiecewiseLinearResponse:
    """Independent piecewise-linear view of one tracer response in age space."""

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
    """Fixed regular-grid coefficients reused for repeated Simpson proposals."""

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
        """Evaluate one shifted-exponential proposal on the prepared grid."""

        density = shifted_exponential_pdf(self.ages, scale=scale, shift=shift)
        return float(np.dot(self.weighted_response, density))


def shifted_exponential_pdf(
    ages: np.ndarray,
    *,
    scale: float,
    shift: np.ndarray | float,
) -> np.ndarray:
    """Return the shifted-exponential density without sampling below support."""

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
    """Return the exact finite-window expectation of an affine response."""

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
    """Evaluate a shifted density on one fixed uniform composite-Simpson grid."""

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
    """Prepare tracer samples and integration weights for a regular grid."""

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
    """Build an independent age interpolation from public chronology knots."""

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
    """Return long-form rows shared by the analytic and CFC sweeps."""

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


# Accuracy and regularity experiment cases


def run_affine_case(config: ExperimentConfig) -> pd.DataFrame:
    """Run the closed-form stress test and the production PyAges operator."""

    shifts = np.linspace(config.shift_min, config.shift_max, config.shift_count)
    tracer = SyntheticTracer(
        name="affine",
        datemin=config.observation_date - config.affine_upper_age,
        datemax=config.observation_date,
        concentration_fn=lambda _date, age: (
            config.affine_intercept + config.affine_slope * np.asarray(age)
        ),
        convolution_initial_bins=1,
    )
    convolution = Convolution(tracer, config.observation_date)
    model = build_lpm("exp_shifted")
    convolution.prepare(model)
    rows: list[dict[str, float | str]] = []

    for scale in config.scales:
        exact = affine_exact_expectation(
            shifts,
            scale=scale,
            upper_age=config.affine_upper_age,
            intercept=config.affine_intercept,
            slope=config.affine_slope,
        )
        pyages_values = []
        for shift in shifts:
            _set_shifted_parameters(model, scale, float(shift))
            pyages_values.append(convolution.convolve(model))
        rows.extend(
            _method_rows(
                case="affine",
                scale=scale,
                shifts=shifts,
                method="pyages_cdf_pfm",
                values=np.asarray(pyages_values),
                reference=exact,
            )
        )
        rows.extend(
            _method_rows(
                case="affine",
                scale=scale,
                shifts=shifts,
                method="closed_form",
                values=exact,
                reference=exact,
            )
        )
        for intervals in config.regular_intervals:
            ages = np.linspace(0.0, config.affine_upper_age, intervals + 1)
            response = config.affine_intercept + config.affine_slope * ages
            values = composite_simpson_sweep(
                ages,
                response,
                shifts,
                scale=scale,
            )
            rows.extend(
                _method_rows(
                    case="affine",
                    scale=scale,
                    shifts=shifts,
                    method=f"simpson_{intervals}",
                    values=values,
                    reference=exact,
                )
            )
    return pd.DataFrame(rows)


def run_cfc11_case(
    config: ExperimentConfig,
) -> tuple[pd.DataFrame, dict[str, float | int], PiecewiseLinearResponse]:
    """Run CFC-11 with PyAges, adaptive quadrature, and uniform Simpson grids."""

    shifts = np.linspace(config.shift_min, config.shift_max, config.shift_count)
    tracer = build_tracer("cfc11")
    upper_age = float(config.observation_date - tracer.datemin)
    response = tracer_response_curve(tracer, config.observation_date)
    model = build_lpm("exp_shifted")
    convolution = Convolution(tracer, config.observation_date)
    started = time.perf_counter()
    convolution.prepare(model)
    preparation_seconds = time.perf_counter() - started
    if convolution.prepared_grid is None:
        raise RuntimeError("PyAges did not prepare a tracer grid")
    rows: list[dict[str, float | str]] = []
    adaptive_diagnostics: list[dict[str, float | int]] = []

    for scale in config.scales:
        print(f"CFC-11 accuracy sweep: scale={scale:g} yr", flush=True)
        pyages_values = []
        adaptive_values = []
        for shift in shifts:
            _set_shifted_parameters(model, scale, float(shift))
            pyages_values.append(convolution.convolve(model))
            value, evaluations, tail_bound = adaptive_expectation(
                response,
                upper_age=upper_age,
                scale=scale,
                shift=float(shift),
                relative_tolerance=config.adaptive_relative_tolerance,
                absolute_tolerance=config.adaptive_absolute_tolerance,
                tail_probability=config.adaptive_tail_probability,
            )
            adaptive_values.append(value)
            adaptive_diagnostics.append(
                {
                    "scale_years": scale,
                    "shift_years": float(shift),
                    "function_evaluations": evaluations,
                    "tail_absolute_bound": tail_bound,
                }
            )
        reference = np.asarray(adaptive_values)
        rows.extend(
            _method_rows(
                case="cfc11_2010",
                scale=scale,
                shifts=shifts,
                method="adaptive_quadrature",
                values=reference,
                reference=reference,
            )
        )
        rows.extend(
            _method_rows(
                case="cfc11_2010",
                scale=scale,
                shifts=shifts,
                method="pyages_cdf_pfm",
                values=np.asarray(pyages_values),
                reference=reference,
            )
        )
        for intervals in config.regular_intervals:
            ages = np.linspace(0.0, upper_age, intervals + 1)
            regular_response = np.asarray(
                tracer.get_concentration(config.observation_date - ages, ages),
                dtype=float,
            )
            values = composite_simpson_sweep(
                ages,
                regular_response,
                shifts,
                scale=scale,
            )
            rows.extend(
                _method_rows(
                    case="cfc11_2010",
                    scale=scale,
                    shifts=shifts,
                    method=f"simpson_{intervals}",
                    values=values,
                    reference=reference,
                )
            )
    diagnostic_frame = pd.DataFrame(adaptive_diagnostics)
    metadata: dict[str, float | int] = {
        "upper_age_years": upper_age,
        "pyages_preparation_seconds": preparation_seconds,
        "pyages_bins": int(convolution.prepared_grid.edges.size - 1),
        "adaptive_median_function_evaluations": float(
            diagnostic_frame["function_evaluations"].median()
        ),
        "adaptive_max_function_evaluations": int(
            diagnostic_frame["function_evaluations"].max()
        ),
        "adaptive_max_tail_absolute_bound": float(
            diagnostic_frame["tail_absolute_bound"].max()
        ),
    }
    return pd.DataFrame(rows), metadata, response


def run_cfc11_time_curve(
    config: ExperimentConfig,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate a CFC-11 chronology for one fixed narrow age distribution."""

    dates = np.linspace(
        config.time_curve_date_min,
        config.time_curve_date_max,
        config.time_curve_date_count,
    )
    tracer = build_tracer("cfc11")
    model = build_lpm("exp_shifted")
    model.set_param_from_array((config.time_curve_scale, config.time_curve_shift))
    rows: list[dict[str, float | str | int]] = []
    for date in dates:
        date_value = float(date)
        upper_age = date_value - float(tracer.datemin)
        response = tracer_response_curve(tracer, date_value)
        adaptive, evaluations, _ = adaptive_expectation(
            response,
            upper_age=upper_age,
            scale=config.time_curve_scale,
            shift=config.time_curve_shift,
            relative_tolerance=config.adaptive_relative_tolerance,
            absolute_tolerance=config.adaptive_absolute_tolerance,
            tail_probability=config.adaptive_tail_probability,
        )
        convolution = Convolution(tracer, date_value)
        convolution.prepare(model)
        values: dict[str, float] = {
            "adaptive_quadrature": adaptive,
            "pyages_cdf_pfm": convolution.convolve(model),
        }
        for intervals in config.regular_intervals:
            kernel = prepare_simpson_kernel(
                tracer,
                date=date_value,
                upper_age=upper_age,
                intervals=intervals,
            )
            values[f"simpson_{intervals}"] = kernel.convolve(
                scale=config.time_curve_scale,
                shift=config.time_curve_shift,
            )
        for method, concentration in values.items():
            rows.append(
                {
                    "observation_date": date_value,
                    "method": method,
                    "scale_years": config.time_curve_scale,
                    "shift_years": config.time_curve_shift,
                    "concentration": concentration,
                    "adaptive_reference": adaptive,
                    "absolute_error": concentration - adaptive,
                    "relative_error": float(
                        _relative_error(
                            np.asarray([concentration]),
                            np.asarray([adaptive]),
                        )[0]
                    ),
                    "adaptive_function_evaluations": evaluations,
                }
            )
    curve = pd.DataFrame(rows)
    summary_rows: list[dict[str, float | str | int]] = []
    for method, group in curve.groupby("method", sort=False):
        ordered = group.sort_values("observation_date")
        concentrations = ordered["concentration"].to_numpy(dtype=float)
        relative = ordered["relative_error"].to_numpy(dtype=float)
        summary_rows.append(
            {
                "method": str(method),
                "sample_count": len(ordered),
                "minimum_concentration": float(np.min(concentrations)),
                "maximum_concentration": float(np.max(concentrations)),
                "maximum_absolute_relative_error": float(np.max(np.abs(relative))),
                "maximum_absolute_second_difference": float(
                    np.max(np.abs(np.diff(concentrations, n=2)))
                ),
            }
        )
    return curve, pd.DataFrame(summary_rows)


def summarize_regularity(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize accuracy and non-physical residual variation by method."""

    rows: list[dict[str, float | str | int]] = []
    grouped = frame.groupby(["case", "scale_years", "method"], sort=True)
    for key, group in grouped:
        if not isinstance(key, tuple) or len(key) != 3:
            raise RuntimeError("regularity grouping did not return three keys")
        case, scale, method = key
        ordered = group.sort_values("shift_years")
        residual = ordered["absolute_error"].to_numpy(dtype=float)
        relative = ordered["relative_error"].to_numpy(dtype=float)
        first_difference = np.diff(residual)
        second_difference = np.diff(residual, n=2)
        rows.append(
            {
                "case": str(case),
                "scale_years": float(scale),
                "method": str(method),
                "sample_count": len(ordered),
                "maximum_absolute_error": float(np.max(np.abs(residual))),
                "p95_absolute_error": float(np.percentile(np.abs(residual), 95)),
                "minimum_relative_error": float(np.min(relative)),
                "maximum_relative_error": float(np.max(relative)),
                "maximum_absolute_relative_error": float(np.max(np.abs(relative))),
                "residual_total_variation": float(np.sum(np.abs(first_difference))),
                "maximum_residual_jump": float(
                    np.max(np.abs(first_difference)) if first_difference.size else 0.0
                ),
                "maximum_second_residual_difference": float(
                    np.max(np.abs(second_difference)) if second_difference.size else 0.0
                ),
            }
        )
    return pd.DataFrame(rows)


# Timing and computational-cost measurements


def _median_elapsed(operation: Callable[[], float], repeat: int) -> tuple[float, float]:
    """Return median elapsed time and a checksum preventing dead-code timing."""

    timings = []
    checksum = 0.0
    for _ in range(repeat):
        started = time.perf_counter()
        checksum = operation()
        timings.append(time.perf_counter() - started)
    if not np.isfinite(checksum):
        raise RuntimeError("timed operation returned a non-finite checksum")
    return median(timings), checksum


def _pyages_timing_total(
    shifts: np.ndarray,
    *,
    scale: float,
    model: Any,
    convolution: Convolution,
    batch_repeat: int,
) -> float:
    """Return the checksum for one timed PyAges sweep."""

    total = 0.0
    for _ in range(batch_repeat):
        for shift in shifts:
            model.set_param_from_array((scale, float(shift)))
            total += convolution.convolve(model)
    return total / batch_repeat


def _adaptive_timing_total(
    shifts: np.ndarray,
    *,
    scale: float,
    response: PiecewiseLinearResponse,
    upper_age: float,
    config: ExperimentConfig,
    batch_repeat: int,
) -> float:
    """Return the checksum for one timed adaptive sweep."""

    total = 0.0
    for _ in range(batch_repeat):
        for shift in shifts:
            value, _, _ = adaptive_expectation(
                response,
                upper_age=upper_age,
                scale=scale,
                shift=float(shift),
                relative_tolerance=config.adaptive_relative_tolerance,
                absolute_tolerance=config.adaptive_absolute_tolerance,
                tail_probability=config.adaptive_tail_probability,
            )
            total += value
    return total / batch_repeat


def _adaptive_timing_counts(
    shifts: np.ndarray,
    *,
    scale: float,
    response: PiecewiseLinearResponse,
    upper_age: float,
    config: ExperimentConfig,
) -> np.ndarray:
    """Return actual scalar integrand counts for one adaptive timing sweep."""

    counts = []
    for shift in shifts:
        _, evaluations, _ = adaptive_expectation(
            response,
            upper_age=upper_age,
            scale=scale,
            shift=float(shift),
            relative_tolerance=config.adaptive_relative_tolerance,
            absolute_tolerance=config.adaptive_absolute_tolerance,
            tail_probability=config.adaptive_tail_probability,
        )
        counts.append(evaluations)
    return np.asarray(counts, dtype=int)


def _simpson_timing_total(
    shifts: np.ndarray,
    *,
    scale: float,
    kernel: PreparedSimpsonKernel,
    batch_repeat: int,
) -> float:
    """Return the checksum for one timed regular-Simpson sweep."""

    total = 0.0
    for _ in range(batch_repeat):
        total += sum(
            kernel.convolve(scale=scale, shift=float(shift)) for shift in shifts
        )
    return total / batch_repeat


def run_timings(
    config: ExperimentConfig,
    response: PiecewiseLinearResponse,
) -> pd.DataFrame:
    """Time all four repeated-evaluation paths on identical CFC cases."""

    shifts = np.linspace(
        config.shift_min,
        config.shift_max,
        config.timing_shift_count,
    )
    tracer = build_tracer("cfc11")
    upper_age = float(config.observation_date - tracer.datemin)
    model = build_lpm("exp_shifted")
    if tuple(model.get_param_names()) != ("mu", "shift"):
        raise RuntimeError("unexpected exp_shifted parameter ordering")
    convolution = Convolution(tracer, config.observation_date)
    started = time.perf_counter()
    convolution.prepare(model)
    pyages_preparation_seconds = time.perf_counter() - started
    if convolution.prepared_grid is None:
        raise RuntimeError("PyAges did not prepare a tracer grid")
    pyages_edges = int(convolution.prepared_grid.edges.size)

    started = time.perf_counter()
    timed_response = tracer_response_curve(tracer, config.observation_date)
    adaptive_preparation_seconds = time.perf_counter() - started
    np.testing.assert_array_equal(timed_response.ages, response.ages)
    np.testing.assert_allclose(
        timed_response.values, response.values, rtol=0.0, atol=0.0
    )

    simpson_kernels: dict[int, PreparedSimpsonKernel] = {}
    simpson_preparation_seconds: dict[int, float] = {}
    for intervals in config.regular_intervals:
        started = time.perf_counter()
        simpson_kernels[intervals] = prepare_simpson_kernel(
            tracer,
            date=config.observation_date,
            upper_age=upper_age,
            intervals=intervals,
        )
        simpson_preparation_seconds[intervals] = time.perf_counter() - started
    rows: list[dict[str, float | str | int]] = []

    for scale in config.scales:
        print(f"CFC-11 timing sweep: scale={scale:g} yr", flush=True)
        adaptive_counts = _adaptive_timing_counts(
            shifts,
            scale=scale,
            response=response,
            upper_age=upper_age,
            config=config,
        )

        pyages_seconds, pyages_checksum = _median_elapsed(
            lambda current_scale=scale: _pyages_timing_total(
                shifts,
                scale=current_scale,
                model=model,
                convolution=convolution,
                batch_repeat=config.pyages_timing_batch,
            ),
            config.timing_repeat,
        )
        adaptive_seconds, adaptive_checksum = _median_elapsed(
            lambda current_scale=scale: _adaptive_timing_total(
                shifts,
                scale=current_scale,
                response=response,
                upper_age=upper_age,
                config=config,
                batch_repeat=config.adaptive_timing_batch,
            ),
            config.timing_repeat,
        )
        if not np.isclose(
            pyages_checksum,
            adaptive_checksum,
            rtol=2.0e-4,
            atol=1.0e-8,
        ):
            raise RuntimeError("timed methods did not compute comparable predictions")
        evaluations = len(shifts)
        pyages_timed_evaluations = evaluations * config.pyages_timing_batch
        adaptive_timed_evaluations = evaluations * config.adaptive_timing_batch
        pyages_unit_seconds = pyages_seconds / pyages_timed_evaluations
        adaptive_unit_seconds = adaptive_seconds / adaptive_timed_evaluations
        common = {
            "scale_years": scale,
            "evaluation_count": evaluations,
            "repeat": config.timing_repeat,
        }
        method_rows: list[dict[str, float | str | int]] = [
            {
                **common,
                "method": "pyages_cdf_pfm",
                "method_preparation_seconds": pyages_preparation_seconds,
                "median_total_seconds": pyages_seconds,
                "timed_evaluation_count": pyages_timed_evaluations,
                "timing_batch_repeat": config.pyages_timing_batch,
                "median_seconds_per_evaluation": pyages_unit_seconds,
                "checksum": pyages_checksum,
                "speed_ratio_vs_pyages": 1.0,
                "regular_grid_nodes": pyages_edges,
                "cumulative_ordinates_per_evaluation": 2 * pyages_edges,
                "integrand_evaluations_mean": np.nan,
                "integrand_evaluations_median": np.nan,
                "integrand_evaluations_maximum": np.nan,
            },
            {
                **common,
                "method": "adaptive_quadrature",
                "method_preparation_seconds": adaptive_preparation_seconds,
                "median_total_seconds": adaptive_seconds,
                "timed_evaluation_count": adaptive_timed_evaluations,
                "timing_batch_repeat": config.adaptive_timing_batch,
                "median_seconds_per_evaluation": adaptive_unit_seconds,
                "checksum": adaptive_checksum,
                "speed_ratio_vs_pyages": adaptive_unit_seconds / pyages_unit_seconds,
                "regular_grid_nodes": np.nan,
                "cumulative_ordinates_per_evaluation": np.nan,
                "integrand_evaluations_mean": float(np.mean(adaptive_counts)),
                "integrand_evaluations_median": float(np.median(adaptive_counts)),
                "integrand_evaluations_maximum": int(np.max(adaptive_counts)),
            },
        ]
        for intervals, kernel in simpson_kernels.items():
            simpson_seconds, simpson_checksum = _median_elapsed(
                lambda current_scale=scale, current_kernel=kernel: (
                    _simpson_timing_total(
                        shifts,
                        scale=current_scale,
                        kernel=current_kernel,
                        batch_repeat=config.simpson_timing_batch,
                    )
                ),
                config.timing_repeat,
            )
            simpson_timed_evaluations = evaluations * config.simpson_timing_batch
            simpson_unit_seconds = simpson_seconds / simpson_timed_evaluations
            method_rows.append(
                {
                    **common,
                    "method": f"simpson_{intervals}",
                    "method_preparation_seconds": simpson_preparation_seconds[
                        intervals
                    ],
                    "median_total_seconds": simpson_seconds,
                    "timed_evaluation_count": simpson_timed_evaluations,
                    "timing_batch_repeat": config.simpson_timing_batch,
                    "median_seconds_per_evaluation": simpson_unit_seconds,
                    "checksum": simpson_checksum,
                    "speed_ratio_vs_pyages": simpson_unit_seconds / pyages_unit_seconds,
                    "regular_grid_nodes": kernel.ages.size,
                    "cumulative_ordinates_per_evaluation": np.nan,
                    "integrand_evaluations_mean": kernel.ages.size,
                    "integrand_evaluations_median": kernel.ages.size,
                    "integrand_evaluations_maximum": kernel.ages.size,
                }
            )
        for row in method_rows:
            seconds = float(row["median_seconds_per_evaluation"])
            for proposal_count in (100, 500, 1000):
                row[f"projected_repeated_seconds_{proposal_count}"] = (
                    proposal_count * seconds
                )
            rows.append(row)
    return pd.DataFrame(rows)


def run_adaptive_tolerance_timings(
    config: ExperimentConfig,
    response: PiecewiseLinearResponse,
) -> pd.DataFrame:
    """Time adaptive quadrature after re-adaptation at every target tolerance."""

    shifts = np.linspace(
        config.shift_min,
        config.shift_max,
        config.timing_shift_count,
    )
    upper_age = float(response.ages[-1])
    rows: list[dict[str, float | int]] = []
    for scale in config.scales:
        reference = _piecewise_linear_shifted_exponential_expectation(
            response,
            shifts,
            scale=scale,
        )
        for tolerance in config.simpson_target_relative_errors:
            tolerance_config = replace(
                config,
                adaptive_relative_tolerance=tolerance,
                adaptive_absolute_tolerance=tolerance,
            )
            values = []
            counts = []
            for shift in shifts:
                value, evaluations, _ = adaptive_expectation(
                    response,
                    upper_age=upper_age,
                    scale=scale,
                    shift=float(shift),
                    relative_tolerance=tolerance,
                    absolute_tolerance=tolerance,
                    tail_probability=config.adaptive_tail_probability,
                )
                values.append(value)
                counts.append(evaluations)
            value_array = np.asarray(values, dtype=float)
            count_array = np.asarray(counts, dtype=int)
            observed_relative_error = np.abs(_relative_error(value_array, reference))
            elapsed, checksum = _median_elapsed(
                lambda current_scale=scale, current_config=tolerance_config: (
                    _adaptive_timing_total(
                        shifts,
                        scale=current_scale,
                        response=response,
                        upper_age=upper_age,
                        config=current_config,
                        batch_repeat=config.adaptive_timing_batch,
                    )
                ),
                config.timing_repeat,
            )
            timed_count = len(shifts) * config.adaptive_timing_batch
            rows.append(
                {
                    "scale_years": scale,
                    "target_relative_tolerance": tolerance,
                    "target_absolute_tolerance": tolerance,
                    "evaluation_count": len(shifts),
                    "timing_repeat": config.timing_repeat,
                    "median_total_seconds": elapsed,
                    "median_seconds_per_evaluation": elapsed / timed_count,
                    "integrand_evaluations_mean": float(np.mean(count_array)),
                    "integrand_evaluations_median": float(np.median(count_array)),
                    "integrand_evaluations_maximum": int(np.max(count_array)),
                    "observed_maximum_absolute_relative_error": float(
                        np.max(observed_relative_error)
                    ),
                    "checksum": checksum,
                }
            )
    return pd.DataFrame(rows)


# Simpson convergence and resolution requirements


def _piecewise_linear_shifted_exponential_expectation(
    response: PiecewiseLinearResponse,
    shifts: np.ndarray,
    *,
    scale: float,
) -> np.ndarray:
    """Integrate the independent piecewise-linear response in closed form."""

    shift_column = np.asarray(shifts, dtype=float)[:, None]
    edges = response.ages[None, :]
    offset = edges - shift_column
    supported = offset > 0.0
    reduced = np.where(supported, offset / scale, 0.0)
    exponential = np.exp(-reduced)
    cdf = np.where(supported, 1.0 - exponential, 0.0)
    first_moment = np.where(
        supported,
        shift_column * cdf + scale * (1.0 - exponential * (1.0 + reduced)),
        0.0,
    )
    mass = np.diff(cdf, axis=1)
    centered_moment = np.diff(first_moment, axis=1) - response.ages[:-1][None, :] * mass
    slopes = np.diff(response.values) / np.diff(response.ages)
    return np.sum(
        response.values[:-1][None, :] * mass + slopes[None, :] * centered_moment,
        axis=1,
    )


def _simpson_phase_stress_shifts(
    config: ExperimentConfig,
    *,
    grid_spacing: float,
) -> np.ndarray:
    """Sample grid phases at several physical shift anchors."""

    last_anchor = max(config.shift_min, config.shift_max - grid_spacing)
    anchors = np.linspace(
        config.shift_min,
        last_anchor,
        config.simpson_anchor_count,
    )
    phases = (
        (np.arange(config.simpson_phase_count, dtype=float) + 0.5)
        / config.simpson_phase_count
        * grid_spacing
    )
    shifts = (anchors[:, None] + phases[None, :]).reshape(-1)
    return shifts[(shifts >= config.shift_min) & (shifts <= config.shift_max)]


def _prepared_simpson_exponential_sweep(
    ages: np.ndarray,
    weighted_response: np.ndarray,
    shifts: np.ndarray,
    *,
    scale: float,
    shift_origin: float,
) -> np.ndarray:
    """Evaluate a prepared Simpson rule from exponential suffix sums."""

    first = int(np.searchsorted(ages, shift_origin, side="left"))
    active_ages = ages[first:]
    terms = weighted_response[first:] * np.exp(-(active_ages - shift_origin) / scale)
    suffix = np.cumsum(terms[::-1])[::-1]
    indices = np.searchsorted(ages, shifts, side="left") - first
    return suffix[indices] * np.exp((shifts - shift_origin) / scale) / scale


def _simpson_requirement_rows(
    convergence: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Bracket tested Simpson resolutions and extrapolate unresolved targets."""

    rows: list[dict[str, float | str | int]] = []
    for scale in config.scales:
        selected = convergence.loc[convergence["scale_years"] == scale].sort_values(
            "intervals"
        )
        tail = selected.tail(min(4, len(selected)))
        first_order_coefficient = float(
            np.median(
                tail["intervals"].to_numpy(dtype=float)
                * tail["maximum_absolute_relative_error"].to_numpy(dtype=float)
            )
        )
        for tolerance in config.simpson_target_relative_errors:
            passing = selected.loc[
                selected["maximum_absolute_relative_error"] <= tolerance
            ]
            if passing.empty:
                first_passing = None
                failing = selected.iloc[-1]
                estimated = max(
                    int(math.ceil(first_order_coefficient / tolerance)),
                    int(failing["intervals"] + 2),
                )
                status = "first_order_extrapolation"
            else:
                first_passing = passing.iloc[0]
                previous = selected.loc[
                    selected["intervals"] < first_passing["intervals"]
                ]
                failing = previous.iloc[-1] if not previous.empty else None
                estimated = int(first_passing["intervals"])
                status = "tested_bracket"
            if estimated % 2:
                estimated += 1
            rows.append(
                {
                    "scale_years": scale,
                    "target_maximum_relative_error": tolerance,
                    "status": status,
                    "last_failing_intervals": (
                        int(failing["intervals"]) if failing is not None else np.nan
                    ),
                    "last_failing_error": (
                        float(failing["maximum_absolute_relative_error"])
                        if failing is not None
                        else np.nan
                    ),
                    "first_passing_intervals": (
                        int(first_passing["intervals"])
                        if first_passing is not None
                        else np.nan
                    ),
                    "first_passing_error": (
                        float(first_passing["maximum_absolute_relative_error"])
                        if first_passing is not None
                        else np.nan
                    ),
                    "first_order_coefficient": first_order_coefficient,
                    "estimated_required_intervals": estimated,
                    "estimated_grid_spacing_years": float(
                        response_upper_age(convergence) / estimated
                    ),
                    "estimated_pdf_ordinates": estimated + 1,
                    "estimated_three_vector_memory_mib": float(
                        3 * (estimated + 1) * np.dtype(float).itemsize / 2**20
                    ),
                }
            )
    return pd.DataFrame(rows)


def response_upper_age(convergence: pd.DataFrame) -> float:
    """Return the unique integration-window upper age stored in a sweep."""

    values = convergence["upper_age_years"].unique()
    if len(values) != 1:
        raise RuntimeError("Simpson convergence must use one integration window")
    return float(values[0])


def run_simpson_convergence(
    config: ExperimentConfig,
    response: PiecewiseLinearResponse,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Measure worst grid-phase error over a wide Simpson-resolution ladder."""

    upper_age = float(response.ages[-1])
    rows: list[dict[str, float | int]] = []
    for intervals in config.simpson_convergence_intervals:
        print(f"Simpson convergence sweep: N={intervals}", flush=True)
        ages = np.linspace(0.0, upper_age, intervals + 1)
        grid_spacing = upper_age / intervals
        weights = np.ones(intervals + 1, dtype=float)
        weights[1:-1:2] = 4.0
        weights[2:-1:2] = 2.0
        weights *= grid_spacing / 3.0
        weighted_response = weights * np.asarray(response(ages), dtype=float)
        shifts = _simpson_phase_stress_shifts(
            config,
            grid_spacing=grid_spacing,
        )
        for scale in config.scales:
            reference = _piecewise_linear_shifted_exponential_expectation(
                response,
                shifts,
                scale=scale,
            )
            values = _prepared_simpson_exponential_sweep(
                ages,
                weighted_response,
                shifts,
                scale=scale,
                shift_origin=config.shift_min,
            )
            relative = np.abs(_relative_error(values, reference))
            rows.append(
                {
                    "scale_years": scale,
                    "intervals": intervals,
                    "pdf_ordinates": intervals + 1,
                    "grid_spacing_years": grid_spacing,
                    "phase_stress_sample_count": len(shifts),
                    "maximum_absolute_relative_error": float(np.max(relative)),
                    "p95_absolute_relative_error": float(np.percentile(relative, 95)),
                    "upper_age_years": upper_age,
                }
            )
    convergence = pd.DataFrame(rows)
    return convergence, _simpson_requirement_rows(convergence, config)


def run_simpson_cost_probe(
    config: ExperimentConfig,
    response: PiecewiseLinearResponse,
) -> pd.DataFrame:
    """Measure prepared regular-Simpson throughput on one large realistic grid."""

    intervals = config.simpson_cost_probe_intervals
    upper_age = float(response.ages[-1])
    started = time.perf_counter()
    ages = np.linspace(0.0, upper_age, intervals + 1)
    weights = np.ones(intervals + 1, dtype=float)
    weights[1:-1:2] = 4.0
    weights[2:-1:2] = 2.0
    weights *= (upper_age / intervals) / 3.0
    kernel = PreparedSimpsonKernel(
        ages=ages,
        weighted_response=np.asarray(response(ages), dtype=float) * weights,
    )
    preparation_seconds = time.perf_counter() - started
    shifts = np.linspace(
        config.shift_min,
        config.shift_max,
        config.simpson_cost_probe_shift_count,
    )
    minimum_ordinates_per_timing = 5_000_000
    batch_repeat = max(
        1,
        int(math.ceil(minimum_ordinates_per_timing / (kernel.ages.size * len(shifts)))),
    )
    timed_evaluations = len(shifts) * batch_repeat
    rows = []
    for scale in config.scales:
        elapsed, checksum = _median_elapsed(
            lambda current_scale=scale: _simpson_timing_total(
                shifts,
                scale=current_scale,
                kernel=kernel,
                batch_repeat=batch_repeat,
            ),
            config.simpson_cost_probe_repeat,
        )
        seconds_per_evaluation = elapsed / timed_evaluations
        rows.append(
            {
                "scale_years": scale,
                "probe_intervals": intervals,
                "probe_pdf_ordinates": kernel.ages.size,
                "preparation_seconds": preparation_seconds,
                "timing_repeat": config.simpson_cost_probe_repeat,
                "timed_evaluation_count": timed_evaluations,
                "median_total_seconds": elapsed,
                "median_seconds_per_evaluation": seconds_per_evaluation,
                "seconds_per_pdf_ordinate": seconds_per_evaluation / kernel.ages.size,
                "checksum": checksum,
            }
        )
    return pd.DataFrame(rows)


def attach_simpson_cost_estimates(
    requirements: pd.DataFrame,
    cost_probe: pd.DataFrame,
) -> pd.DataFrame:
    """Project repeated-evaluation cost from the large prepared-grid probe."""

    merged = requirements.merge(
        cost_probe.loc[
            :,
            [
                "scale_years",
                "probe_intervals",
                "median_seconds_per_evaluation",
                "seconds_per_pdf_ordinate",
            ],
        ],
        on="scale_years",
        how="left",
        validate="many_to_one",
    )
    merged["projected_seconds_per_evaluation"] = (
        merged["estimated_pdf_ordinates"] * merged["seconds_per_pdf_ordinate"]
    )
    merged["projected_seconds_1000_evaluations"] = (
        1000.0 * merged["projected_seconds_per_evaluation"]
    )
    return merged


def build_same_tolerance_costs(
    requirements: pd.DataFrame,
    adaptive_timings: pd.DataFrame,
    pyages_hot_path: pd.DataFrame,
) -> pd.DataFrame:
    """Compare prepared forward costs at the same requested tolerance."""

    pyages = pyages_hot_path.loc[
        pyages_hot_path["tracer_count"] == 1,
        ["scale_years", "varying_parameters_seconds_per_evaluation"],
    ].rename(
        columns={
            "varying_parameters_seconds_per_evaluation": (
                "pyages_seconds_per_evaluation"
            )
        }
    )
    adaptive = adaptive_timings.loc[
        :,
        [
            "scale_years",
            "target_relative_tolerance",
            "median_seconds_per_evaluation",
            "integrand_evaluations_mean",
            "integrand_evaluations_maximum",
            "observed_maximum_absolute_relative_error",
        ],
    ].rename(
        columns={
            "target_relative_tolerance": "target_maximum_relative_error",
            "median_seconds_per_evaluation": "adaptive_seconds_per_evaluation",
            "integrand_evaluations_mean": "adaptive_integrand_evaluations_mean",
            "integrand_evaluations_maximum": ("adaptive_integrand_evaluations_maximum"),
            "observed_maximum_absolute_relative_error": (
                "adaptive_observed_maximum_absolute_relative_error"
            ),
        }
    )
    comparison = requirements.merge(
        pyages,
        on="scale_years",
        how="left",
        validate="many_to_one",
    ).merge(
        adaptive,
        on=["scale_years", "target_maximum_relative_error"],
        how="left",
        validate="one_to_one",
    )
    comparison["simpson_to_pyages_time_ratio"] = (
        comparison["projected_seconds_per_evaluation"]
        / comparison["pyages_seconds_per_evaluation"]
    )
    comparison["adaptive_to_pyages_time_ratio"] = (
        comparison["adaptive_seconds_per_evaluation"]
        / comparison["pyages_seconds_per_evaluation"]
    )
    comparison["simpson_seconds_1000_evaluations"] = (
        1000.0 * comparison["projected_seconds_per_evaluation"]
    )
    comparison["adaptive_seconds_1000_evaluations"] = (
        1000.0 * comparison["adaptive_seconds_per_evaluation"]
    )
    comparison["pyages_seconds_1000_evaluations"] = (
        1000.0 * comparison["pyages_seconds_per_evaluation"]
    )
    return comparison


# PyAges prepared hot-path audit


def _pyages_group_varying_total(
    group: ConvolutionTracers,
    model: Any,
    parameter_vectors: np.ndarray,
) -> float:
    """Evaluate the production calibration hot path for varying proposals."""

    total = 0.0
    for parameters in parameter_vectors:
        model.set_param_from_array(parameters)
        total += sum(group.convolve(model))
    return total


def _pyages_group_fixed_total(
    group: ConvolutionTracers,
    model: Any,
    evaluation_count: int,
) -> float:
    """Evaluate the article-style prepared path at fixed parameters."""

    total = 0.0
    for _ in range(evaluation_count):
        total += sum(group.convolve(model))
    return total


def _pyages_parameter_update_total(
    model: Any,
    parameter_vectors: np.ndarray,
) -> float:
    """Measure validated parameter mutation separately from convolution."""

    total = 0.0
    for parameters in parameter_vectors:
        model.set_param_from_array(parameters)
        total += float(parameters[0] + parameters[1])
    return total


def run_pyages_hot_path_audit(config: ExperimentConfig) -> pd.DataFrame:
    """Time the exact prepared path used by one- and four-tracer calibrations."""

    tracer_sets = (("cfc11",), ("cfc11", "cfc12", "cfc113", "sf6"))
    rows: list[dict[str, float | str | int | bool]] = []
    for tracer_names in tracer_sets:
        model = build_lpm("exp_shifted")
        if tuple(model.get_param_names()) != ("mu", "shift"):
            raise RuntimeError("unexpected exp_shifted parameter ordering")
        prepared_group = ConvolutionTracers(
            names=list(tracer_names), date=config.observation_date
        )
        started = time.perf_counter()
        prepared_group.prepare(model)
        preparation_seconds = time.perf_counter() - started
        grids = tuple(
            convolution.prepared_grid for convolution in prepared_group.convolutions
        )
        kernels = tuple(
            vars(convolution)["_prepared_integration_kernel"]
            for convolution in prepared_group.convolutions
        )
        if any(grid is None for grid in grids) or any(
            kernel is None for kernel in kernels
        ):
            raise RuntimeError("PyAges hot-path audit did not prepare every cache")
        started = time.perf_counter()
        group = prepared_group.clone_prepared()
        clone_seconds = time.perf_counter() - started
        clone_shares_grids = all(
            convolution.prepared_grid is grid
            for convolution, grid in zip(group.convolutions, grids, strict=True)
        )
        clone_shares_kernels = all(
            vars(convolution)["_prepared_integration_kernel"] is kernel
            for convolution, kernel in zip(group.convolutions, kernels, strict=True)
        )
        if not clone_shares_grids or not clone_shares_kernels:
            raise RuntimeError("PyAges chain clone did not share immutable caches")
        shifts = np.resize(
            np.linspace(
                config.shift_min,
                config.shift_max,
                config.timing_shift_count,
            ),
            config.pyages_hot_path_evaluation_count,
        )
        for scale in config.scales:
            parameter_vectors = np.column_stack((np.full(shifts.size, scale), shifts))
            model.set_param_from_array((scale, float(shifts[0])))
            fixed_seconds, fixed_checksum = _median_elapsed(
                lambda current_group=group, current_model=model: (
                    _pyages_group_fixed_total(
                        current_group,
                        current_model,
                        config.pyages_hot_path_evaluation_count,
                    )
                ),
                config.pyages_hot_path_repeat,
            )
            varying_seconds, varying_checksum = _median_elapsed(
                lambda current_group=group, current_model=model, current_parameters=parameter_vectors: (
                    _pyages_group_varying_total(
                        current_group, current_model, current_parameters
                    )
                ),
                config.pyages_hot_path_repeat,
            )
            update_seconds, update_checksum = _median_elapsed(
                lambda current_model=model, current_parameters=parameter_vectors: (
                    _pyages_parameter_update_total(current_model, current_parameters)
                ),
                config.pyages_hot_path_repeat,
            )
            count = config.pyages_hot_path_evaluation_count
            rows.append(
                {
                    "scale_years": scale,
                    "tracer_count": len(tracer_names),
                    "tracers": ",".join(tracer_names),
                    "prepared_bins_total": sum(
                        int(grid.edges.size - 1) for grid in grids if grid is not None
                    ),
                    "preparation_seconds": preparation_seconds,
                    "chain_clone_seconds": clone_seconds,
                    "evaluation_count": count,
                    "timing_repeat": config.pyages_hot_path_repeat,
                    "fixed_parameters_seconds_per_evaluation": fixed_seconds / count,
                    "varying_parameters_seconds_per_evaluation": varying_seconds
                    / count,
                    "parameter_update_seconds_per_evaluation": update_seconds / count,
                    "varying_parameters_seconds_1000_evaluations": 1000.0
                    * varying_seconds
                    / count,
                    "fixed_checksum": fixed_checksum,
                    "varying_checksum": varying_checksum,
                    "parameter_update_checksum": update_checksum,
                    "prepared_grid_identity_reused": all(
                        convolution.prepared_grid is grid
                        for convolution, grid in zip(
                            group.convolutions, grids, strict=True
                        )
                    ),
                    "prepared_kernel_identity_reused": all(
                        vars(convolution)["_prepared_integration_kernel"] is kernel
                        for convolution, kernel in zip(
                            group.convolutions, kernels, strict=True
                        )
                    ),
                    "chain_clone_shares_prepared_grid": clone_shares_grids,
                    "chain_clone_shares_prepared_kernel": clone_shares_kernels,
                    "tracer_history_re_evaluations": 0,
                }
            )
    return pd.DataFrame(rows)


# Publication-size figures


def _method_label(method: str) -> str:
    """Return compact labels used consistently in figures and tables."""

    if method == "pyages_cdf_pfm":
        return "PyAges CDF–PFM"
    if method == "adaptive_quadrature":
        return "Adaptive quadrature"
    if method == "closed_form":
        return "Closed form"
    if method.startswith("simpson_"):
        return f"Regular Simpson ({method.split('_', 1)[1]} intervals)"
    return method


def _method_color(method: str) -> str:
    """Return publication-safe colors shared across all generated figures."""

    if method == "pyages_cdf_pfm":
        return "#0072B2"
    if method in {"adaptive_quadrature", "closed_form"}:
        return "#111111"
    if method.endswith("200") or method.endswith("40"):
        return "#D55E00"
    return "#CC79A7"


def _figure_method_label(method: str) -> str:
    """Return short labels that remain legible at publication column widths."""

    if method == "pyages_cdf_pfm":
        return "PyAges"
    if method == "adaptive_quadrature":
        return "Adaptive"
    if method == "closed_form":
        return "Exact"
    if method.startswith("simpson_"):
        return f"Simpson, N={method.split('_', 1)[1]}"
    return method


def _set_scale_ticks(axis: Any, scales: Sequence[float]) -> None:
    """Show only tested exponential scales on a logarithmic x axis."""

    axis.set_xticks(scales)
    axis.set_xticklabels([f"{scale:g}" for scale in scales])
    axis.xaxis.set_minor_locator(NullLocator())


def plot_affine_case(
    frame: pd.DataFrame,
    summary: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot the closed-form aliasing mechanism and its width dependence."""

    focus_scale = config.figure_focus_scale
    focus_limit = min(config.shift_max, config.shift_min + 1.05)
    focus = frame.loc[
        (frame["scale_years"] == focus_scale) & (frame["shift_years"] <= focus_limit)
    ]
    with plt.rc_context(PUBLICATION_RC):
        figure = plt.figure(
            figsize=(mm_to_in(180), mm_to_in(112)),
            layout="constrained",
        )
        grid = figure.add_gridspec(2, 2)
        axes = (
            figure.add_subplot(grid[0, 0]),
            figure.add_subplot(grid[0, 1]),
            figure.add_subplot(grid[1, :]),
        )
        for method, group in focus.groupby("method", sort=False):
            style: dict[str, Any]
            if method == "closed_form":
                style = {"linewidth": 2.2, "linestyle": "-"}
            elif method == "pyages_cdf_pfm":
                style = {"linewidth": 1.2, "linestyle": "--"}
            else:
                style = {"linewidth": 1.0, "alpha": 0.85}
            axes[0].plot(
                group["shift_years"],
                group["concentration"],
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
                **style,
            )
        axes[0].set(
            xlabel="Shift $s$ (yr)",
            ylabel="Predicted concentration",
            title=f"a  Affine response, $\\mu={focus_scale:g}$ yr",
        )

        for method, group in focus.groupby("method", sort=False):
            if not str(method).startswith("simpson_"):
                continue
            axes[1].plot(
                group["shift_years"],
                100.0 * group["relative_error"],
                color=_method_color(str(method)),
                linewidth=1.0,
                label=_figure_method_label(str(method)),
            )
        axes[1].axhline(0.0, color="#555555", linewidth=0.7)
        axes[1].set(
            xlabel="Shift $s$ (yr)",
            ylabel="Relative error (%)",
            title="b  Grid phase",
        )

        analytic_summary = summary.loc[
            (summary["case"] == "affine") & summary["method"].str.startswith("simpson_")
        ]
        for method, group in analytic_summary.groupby("method", sort=False):
            ordered = group.sort_values("scale_years")
            axes[2].plot(
                ordered["scale_years"],
                100.0 * ordered["maximum_absolute_relative_error"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axes[2].set_xscale("log")
        axes[2].set_yscale("log")
        _set_scale_ticks(axes[2], config.scales)
        axes[2].set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Maximum absolute error (%)",
            title="c  Width sensitivity",
        )
        handles, labels = axes[0].get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            ncol=min(4, len(labels)),
            frameon=False,
        )
        save_pdf_png(
            figure,
            output,
            "figure1_affine_regular_grid_aliasing",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


def plot_cfc11_case(
    frame: pd.DataFrame,
    summary: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot the same aliasing mechanism on the distributed CFC-11 tracer."""

    focus_scale = config.figure_focus_scale
    focus_limit = min(config.shift_max, config.shift_min + 1.05)
    focus = frame.loc[
        (frame["scale_years"] == focus_scale) & (frame["shift_years"] <= focus_limit)
    ]
    with plt.rc_context(PUBLICATION_RC):
        figure = plt.figure(
            figsize=(mm_to_in(180), mm_to_in(112)),
            layout="constrained",
        )
        grid = figure.add_gridspec(2, 2)
        axes = (
            figure.add_subplot(grid[0, 0]),
            figure.add_subplot(grid[0, 1]),
            figure.add_subplot(grid[1, :]),
        )
        for method, group in focus.groupby("method", sort=False):
            style: dict[str, Any]
            if method == "adaptive_quadrature":
                style = {"linewidth": 2.2, "linestyle": "-", "zorder": 4}
            elif method == "pyages_cdf_pfm":
                style = {"linewidth": 1.3, "linestyle": "--", "zorder": 5}
            else:
                style = {"linewidth": 1.0, "alpha": 0.85, "zorder": 2}
            axes[0].plot(
                group["shift_years"],
                group["concentration"],
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
                **style,
            )
        axes[0].set(
            xlabel="Shift $s$ (yr)",
            ylabel="CFC-11 (pptv)",
            title=f"a  CFC-11 in 2010, $\\mu={focus_scale:g}$ yr",
        )

        for method, group in focus.groupby("method", sort=False):
            if method == "adaptive_quadrature":
                continue
            axes[1].plot(
                group["shift_years"],
                100.0 * group["relative_error"],
                color=_method_color(str(method)),
                linewidth=1.0,
                label=_figure_method_label(str(method)),
            )
        axes[1].axhline(0.0, color="#555555", linewidth=0.7)
        axes[1].set(
            xlabel="Shift $s$ (yr)",
            ylabel="Error versus adaptive reference (%)",
            title="b  Residual regularity",
        )

        cfc_summary = summary.loc[
            (summary["case"] == "cfc11_2010")
            & (summary["method"] != "adaptive_quadrature")
        ]
        for method, group in cfc_summary.groupby("method", sort=False):
            ordered = group.sort_values("scale_years")
            axes[2].plot(
                ordered["scale_years"],
                100.0 * ordered["maximum_absolute_relative_error"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axes[2].set_xscale("log")
        axes[2].set_yscale("log")
        _set_scale_ticks(axes[2], config.scales)
        axes[2].set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Maximum absolute error (%)",
            title="c  Accuracy envelope",
        )
        handles, labels = axes[0].get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            ncol=min(4, len(labels)),
            frameon=False,
        )
        save_pdf_png(
            figure,
            output,
            "figure2_cfc11_prediction_regularity",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


def plot_affine_panels(
    frame: pd.DataFrame,
    summary: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Export each affine composite panel as a publication-ready figure."""

    focus_scale = config.figure_focus_scale
    focus_limit = min(config.shift_max, config.shift_min + 1.05)
    focus = frame.loc[
        (frame["scale_years"] == focus_scale) & (frame["shift_years"] <= focus_limit)
    ]
    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(82)), constrained_layout=True
        )
        for method, group in focus.groupby("method", sort=False):
            style: dict[str, Any]
            if method == "closed_form":
                style = {"linewidth": 2.2, "linestyle": "-"}
            elif method == "pyages_cdf_pfm":
                style = {"linewidth": 1.2, "linestyle": "--"}
            else:
                style = {"linewidth": 1.0, "alpha": 0.85}
            axis.plot(
                group["shift_years"],
                group["concentration"],
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
                **style,
            )
        axis.set(
            xlabel="Shift $s$ (yr)",
            ylabel="Predicted concentration",
            title=f"Affine response, $\\mu={focus_scale:g}$ yr",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            frameon=False,
            ncol=2,
        )
        save_pdf_png(
            figure,
            output,
            "figure1a_affine_concentration_aliasing",
            dpi=config.figure_dpi,
        )
        plt.close(figure)

        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(78)), constrained_layout=True
        )
        for method, group in focus.groupby("method", sort=False):
            if not str(method).startswith("simpson_"):
                continue
            axis.plot(
                group["shift_years"],
                100.0 * group["relative_error"],
                color=_method_color(str(method)),
                linewidth=1.0,
                label=_figure_method_label(str(method)),
            )
        axis.axhline(0.0, color="#555555", linewidth=0.7)
        axis.set(
            xlabel="Shift $s$ (yr)",
            ylabel="Relative error (%)",
            title="Regular-grid phase error",
        )
        axis.legend(frameon=False)
        save_pdf_png(
            figure, output, "figure1b_affine_grid_phase", dpi=config.figure_dpi
        )
        plt.close(figure)

        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(64)), constrained_layout=True
        )
        selected = summary.loc[
            (summary["case"] == "affine") & summary["method"].str.startswith("simpson_")
        ]
        for method, group in selected.groupby("method", sort=False):
            ordered = group.sort_values("scale_years")
            axis.plot(
                ordered["scale_years"],
                100.0 * ordered["maximum_absolute_relative_error"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axis.set_xscale("log")
        axis.set_yscale("log")
        _set_scale_ticks(axis, config.scales)
        axis.set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Maximum absolute error (%)",
            title="Width sensitivity",
        )
        axis.legend(frameon=False)
        save_pdf_png(
            figure, output, "figure1c_affine_width_sensitivity", dpi=config.figure_dpi
        )
        plt.close(figure)


def plot_cfc11_panels(
    frame: pd.DataFrame,
    summary: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Export each CFC-11 composite panel as a publication-ready figure."""

    focus_scale = config.figure_focus_scale
    focus_limit = min(config.shift_max, config.shift_min + 1.05)
    focus = frame.loc[
        (frame["scale_years"] == focus_scale) & (frame["shift_years"] <= focus_limit)
    ]
    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(82)), constrained_layout=True
        )
        for method, group in focus.groupby("method", sort=False):
            style: dict[str, Any]
            if method == "adaptive_quadrature":
                style = {"linewidth": 2.2, "linestyle": "-", "zorder": 4}
            elif method == "pyages_cdf_pfm":
                style = {"linewidth": 1.3, "linestyle": "--", "zorder": 5}
            else:
                style = {"linewidth": 1.0, "alpha": 0.85, "zorder": 2}
            axis.plot(
                group["shift_years"],
                group["concentration"],
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
                **style,
            )
        axis.set(
            xlabel="Shift $s$ (yr)",
            ylabel="CFC-11 (pptv)",
            title=f"CFC-11 in 2010, $\\mu={focus_scale:g}$ yr",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            frameon=False,
            ncol=2,
        )
        save_pdf_png(
            figure,
            output,
            "figure2a_cfc11_concentration_aliasing",
            dpi=config.figure_dpi,
        )
        plt.close(figure)

        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(78)), constrained_layout=True
        )
        for method, group in focus.groupby("method", sort=False):
            if method == "adaptive_quadrature":
                continue
            axis.plot(
                group["shift_years"],
                100.0 * group["relative_error"],
                color=_method_color(str(method)),
                linewidth=1.0,
                label=_figure_method_label(str(method)),
            )
        axis.axhline(0.0, color="#555555", linewidth=0.7)
        axis.set(
            xlabel="Shift $s$ (yr)",
            ylabel="Error versus adaptive reference (%)",
            title="Prediction residuals",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            frameon=False,
            ncol=2,
        )
        save_pdf_png(
            figure, output, "figure2b_cfc11_residual_regularity", dpi=config.figure_dpi
        )
        plt.close(figure)

        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(78)), constrained_layout=True
        )
        selected = summary.loc[
            (summary["case"] == "cfc11_2010")
            & (summary["method"] != "adaptive_quadrature")
        ]
        for method, group in selected.groupby("method", sort=False):
            ordered = group.sort_values("scale_years")
            axis.plot(
                ordered["scale_years"],
                100.0 * ordered["maximum_absolute_relative_error"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axis.set_xscale("log")
        axis.set_yscale("log")
        _set_scale_ticks(axis, config.scales)
        axis.set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Maximum absolute error (%)",
            title="Accuracy envelope",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            frameon=False,
            ncol=2,
        )
        save_pdf_png(
            figure, output, "figure2c_cfc11_accuracy_envelope", dpi=config.figure_dpi
        )
        plt.close(figure)


def plot_timings(frame: pd.DataFrame, output: Path, config: ExperimentConfig) -> None:
    """Plot per-evaluation wall time and adaptive/PyAges ratios."""

    with plt.rc_context(PUBLICATION_RC):
        figure, axes = plt.subplots(
            1,
            2,
            figsize=(mm_to_in(130), mm_to_in(63)),
            constrained_layout=True,
        )
        for method, group in frame.groupby("method", sort=False):
            ordered = group.sort_values("scale_years")
            axes[0].plot(
                ordered["scale_years"],
                1000.0 * ordered["median_seconds_per_evaluation"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axes[0].set_xscale("log")
        axes[0].set_yscale("log")
        _set_scale_ticks(axes[0], config.scales)
        axes[0].set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Median time per evaluation (ms)",
            title="a  Repeated forward cost",
        )
        axes[0].legend(frameon=False)

        adaptive = frame.loc[frame["method"] == "adaptive_quadrature"].sort_values(
            "scale_years"
        )
        axes[1].plot(
            adaptive["scale_years"],
            adaptive["speed_ratio_vs_pyages"],
            marker="o",
            color="#009E73",
        )
        axes[1].axhline(1.0, color="#555555", linewidth=0.7)
        axes[1].set_xscale("log")
        axes[1].set_yscale("log")
        _set_scale_ticks(axes[1], config.scales)
        axes[1].set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Adaptive / PyAges time ratio",
            title="b  Method-specific speed ratio",
        )
        save_pdf_png(
            figure,
            output,
            "figure3_repeated_evaluation_cost",
            dpi=config.figure_dpi,
        )
        plt.close(figure)

        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(78)), constrained_layout=True
        )
        for method, group in frame.groupby("method", sort=False):
            ordered = group.sort_values("scale_years")
            axis.plot(
                ordered["scale_years"],
                1000.0 * ordered["median_seconds_per_evaluation"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axis.set_xscale("log")
        axis.set_yscale("log")
        _set_scale_ticks(axis, config.scales)
        axis.set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Median time per evaluation (ms)",
            title="Repeated forward cost",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            frameon=False,
            ncol=2,
        )
        save_pdf_png(
            figure, output, "figure3a_repeated_evaluation_cost", dpi=config.figure_dpi
        )
        plt.close(figure)

        figure, axis = plt.subplots(
            figsize=(mm_to_in(88), mm_to_in(76)), constrained_layout=True
        )
        for method, group in frame.groupby("method", sort=False):
            if method == "pyages_cdf_pfm":
                continue
            ordered = group.sort_values("scale_years")
            axis.plot(
                ordered["scale_years"],
                ordered["speed_ratio_vs_pyages"],
                marker="o",
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
            )
        axis.axhline(1.0, color="#555555", linewidth=0.7)
        axis.set_xscale("log")
        axis.set_yscale("log")
        _set_scale_ticks(axis, config.scales)
        axis.set(
            xlabel="Exponential scale $\\mu$ (yr)",
            ylabel="Time ratio versus PyAges",
            title="Relative forward cost",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            frameon=False,
            ncol=2,
        )
        save_pdf_png(
            figure, output, "figure3b_relative_evaluation_cost", dpi=config.figure_dpi
        )
        plt.close(figure)


def plot_simpson_convergence(
    convergence: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot phase-robust Simpson error against the number of regular intervals."""

    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(
            figsize=(mm_to_in(120), mm_to_in(88)), constrained_layout=True
        )
        colors = plt.colormaps["viridis"](np.linspace(0.05, 0.9, len(config.scales)))
        for color, scale in zip(colors, config.scales, strict=True):
            selected = convergence.loc[convergence["scale_years"] == scale].sort_values(
                "intervals"
            )
            axis.plot(
                selected["intervals"],
                100.0 * selected["maximum_absolute_relative_error"],
                marker="o",
                markersize=3.0,
                linewidth=1.0,
                color=color,
                label=f"$\\mu={scale:g}$ yr",
            )
        for tolerance, linestyle in ((1.0e-2, "--"), (1.0e-3, ":"), (1.0e-4, "-.")):
            axis.axhline(
                100.0 * tolerance,
                color="#555555",
                linewidth=0.8,
                linestyle=linestyle,
            )
        axis.axvline(200, color="#D55E00", linewidth=0.8, alpha=0.6)
        axis.axvline(1000, color="#CC79A7", linewidth=0.8, alpha=0.6)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set(
            xlabel="Regular Simpson intervals $N$",
            ylabel="Worst phase-swept relative error (%)",
            title="Resolution needed by regular-grid Simpson",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            ncol=4,
            frameon=False,
        )
        save_pdf_png(
            figure,
            output,
            "figure4_simpson_resolution_requirement",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


def plot_cfc11_time_curve(
    curve: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot the CFC chronology generated by one fixed narrow distribution."""

    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(
            figsize=(mm_to_in(120), mm_to_in(88)), constrained_layout=True
        )
        for method, group in curve.groupby("method", sort=False):
            if method == "adaptive_quadrature":
                style: dict[str, Any] = {
                    "linewidth": 2.2,
                    "linestyle": "-",
                    "zorder": 4,
                }
            elif method == "pyages_cdf_pfm":
                style = {"linewidth": 1.4, "linestyle": "--", "zorder": 5}
            else:
                style = {"linewidth": 1.0, "alpha": 0.85, "zorder": 2}
            ordered = group.sort_values("observation_date")
            axis.plot(
                ordered["observation_date"],
                ordered["concentration"],
                color=_method_color(str(method)),
                label=_figure_method_label(str(method)),
                **style,
            )
        axis.set(
            xlabel="Observation date",
            ylabel="Predicted CFC-11 (pptv)",
            title=(
                "Forward CFC-11 curve, "
                f"$\\mu={config.time_curve_scale:g}$ yr, "
                f"$s={config.time_curve_shift:g}$ yr"
            ),
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            ncol=2,
            frameon=False,
        )
        save_pdf_png(
            figure,
            output,
            "figure5_cfc11_time_curve_aliasing",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


def plot_same_tolerance_speed_ratios(
    comparison: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot alternative/PyAges time ratios at matched requested tolerances."""

    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(
            figsize=(mm_to_in(120), mm_to_in(88)), constrained_layout=True
        )
        colors = plt.colormaps["viridis"](np.linspace(0.05, 0.9, len(config.scales)))
        for color, scale in zip(colors, config.scales, strict=True):
            selected = comparison.loc[comparison["scale_years"] == scale].sort_values(
                "target_maximum_relative_error", ascending=False
            )
            x_values = 100.0 * selected["target_maximum_relative_error"]
            axis.plot(
                x_values,
                selected["simpson_to_pyages_time_ratio"],
                marker="o",
                markersize=3.0,
                linewidth=1.0,
                color=color,
                label=f"$\\mu={scale:g}$ yr",
            )
            axis.scatter(
                x_values,
                selected["adaptive_to_pyages_time_ratio"],
                marker="*",
                s=24,
                color=color,
                zorder=5,
            )
        axis.plot([], [], color="#555555", marker="o", label="Simpson")
        axis.plot(
            [],
            [],
            color="#555555",
            marker="*",
            linestyle="none",
            label="Adaptive",
        )
        axis.axhline(1.0, color="#555555", linewidth=0.8, linestyle="--")
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.invert_xaxis()
        axis.set(
            xlabel="Requested relative tolerance (%)",
            ylabel="Prepared time / PyAges prepared time",
            title="Forward cost at matched requested tolerance",
        )
        handles, labels = axis.get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            loc="outside lower center",
            ncol=3,
            frameon=False,
        )
        save_pdf_png(
            figure,
            output,
            "figure6_same_tolerance_speed_ratio",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


# Machine-readable tables and human-readable report


def _markdown_table(frame: pd.DataFrame) -> str:
    """Render a compact Markdown table without an optional dependency."""

    columns = list(frame.columns)
    header = "| " + " | ".join(columns) + " |"
    divider = "| " + " | ".join("---" for _ in columns) + " |"
    rows = [
        "| " + " | ".join(str(value) for value in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *rows])


def _report_tables(
    summary: pd.DataFrame,
    timings: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return rounded tables used in the generated report."""

    selected = summary.loc[
        summary["method"].isin(
            [
                "pyages_cdf_pfm",
                *sorted(
                    method
                    for method in summary["method"].unique()
                    if str(method).startswith("simpson_")
                ),
            ]
        )
    ].copy()
    selected["method"] = selected["method"].map(_method_label)
    selected["relative error min (%)"] = 100.0 * selected["minimum_relative_error"]
    selected["relative error max (%)"] = 100.0 * selected["maximum_relative_error"]
    selected["max residual jump"] = selected["maximum_residual_jump"]
    affine = selected.loc[selected["case"] == "affine", :]
    cfc = selected.loc[selected["case"] == "cfc11_2010", :]
    report_columns = [
        "scale_years",
        "method",
        "relative error min (%)",
        "relative error max (%)",
        "max residual jump",
    ]
    timing = timings.copy()
    timing["numerical investment"] = timing.apply(
        lambda row: (
            f"{int(row['regular_grid_nodes'])} edges; "
            f"{int(row['cumulative_ordinates_per_evaluation'])} CDF/PFM ordinates"
            if row["method"] == "pyages_cdf_pfm"
            else (
                f"mean {row['integrand_evaluations_mean']:.0f}; "
                f"max {row['integrand_evaluations_maximum']:.0f} integrand calls"
                if row["method"] == "adaptive_quadrature"
                else f"{int(row['regular_grid_nodes'])} PDF ordinates"
            )
        ),
        axis=1,
    )
    timing["method"] = timing["method"].map(_method_label)
    timing["preparation (ms)"] = 1000.0 * timing["method_preparation_seconds"]
    timing["time (ms/evaluation)"] = 1000.0 * timing["median_seconds_per_evaluation"]
    timing["time/PyAges ratio"] = timing["speed_ratio_vs_pyages"]
    timing["100 evaluations (s)"] = timing["projected_repeated_seconds_100"]
    timing["500 evaluations (s)"] = timing["projected_repeated_seconds_500"]
    timing["1000 evaluations (s)"] = timing["projected_repeated_seconds_1000"]
    timing_columns = [
        "scale_years",
        "method",
        "numerical investment",
        "preparation (ms)",
        "time (ms/evaluation)",
        "time/PyAges ratio",
        "100 evaluations (s)",
        "500 evaluations (s)",
        "1000 evaluations (s)",
    ]
    return (
        affine.loc[:, report_columns].round(6),
        cfc.loc[:, report_columns].round(6),
        timing.loc[:, timing_columns].round(6),
    )


def _format_large_count(value: float | int) -> str:
    """Format numerical-work counts compactly for Markdown tables."""

    numeric = float(value)
    if numeric >= 1.0e9:
        return f"{numeric:.3g}"
    return f"{int(round(numeric)):,}".replace(",", " ")


def _format_duration(seconds: float) -> str:
    """Format a projected runtime over useful human timescales."""

    if seconds < 1.0e-3:
        return f"{1.0e6 * seconds:.2g} µs"
    if seconds < 1.0:
        return f"{1000.0 * seconds:.3g} ms"
    if seconds < 120.0:
        return f"{seconds:.3g} s"
    if seconds < 7200.0:
        return f"{seconds / 60.0:.3g} min"
    if seconds < 172800.0:
        return f"{seconds / 3600.0:.3g} h"
    if seconds < 365.25 * 86400.0:
        return f"{seconds / 86400.0:.3g} j"
    return f"{seconds / (365.25 * 86400.0):.3g} ans"


def _format_memory(mebibytes: float) -> str:
    """Format the memory lower bound of three double-precision vectors."""

    if mebibytes < 1024.0:
        return f"{mebibytes:.3g} Mio"
    gibibytes = mebibytes / 1024.0
    if gibibytes < 1024.0:
        return f"{gibibytes:.3g} Gio"
    return f"{gibibytes / 1024.0:.3g} Tio"


def _simpson_requirement_report_table(requirements: pd.DataFrame) -> pd.DataFrame:
    """Return the tested brackets and extrapolated Simpson investments."""

    rows = []
    for row in requirements.to_dict(orient="records"):
        target = float(row["target_maximum_relative_error"])
        target_label = f"{100.0 * target:g} %" if target >= 1.0e-4 else f"{target:.0e}"
        first_passing = float(row["first_passing_intervals"])
        last_failing = float(row["last_failing_intervals"])
        if np.isfinite(first_passing):
            bracket = (
                f"{_format_large_count(last_failing)}–"
                f"{_format_large_count(first_passing)}"
                if np.isfinite(last_failing)
                else f"≤ {_format_large_count(first_passing)}"
            )
            evidence = "mesuré"
        else:
            bracket = f"> {_format_large_count(last_failing)}"
            evidence = "extrapolé (ordre 1)"
        rows.append(
            {
                "mu (an)": f"{float(row['scale_years']):g}",
                "erreur max visée": target_label,
                "encadrement testé de N": bracket,
                "N retenu/estimé": _format_large_count(
                    row["estimated_required_intervals"]
                ),
                "preuve": evidence,
                "coût de 1 000 évaluations": _format_duration(
                    float(row["projected_seconds_1000_evaluations"])
                ),
                "mémoire min. (3 vecteurs)": _format_memory(
                    float(row["estimated_three_vector_memory_mib"])
                ),
            }
        )
    return pd.DataFrame(rows)


def _pyages_hot_path_report_table(hot_path: pd.DataFrame) -> pd.DataFrame:
    """Return a compact view of fixed and varying prepared PyAges timings."""

    table = hot_path.copy()
    table["mu (an)"] = table["scale_years"].map(lambda value: f"{value:g}")
    table["traceurs"] = table["tracer_count"].astype(int)
    table["bins préparés"] = table["prepared_bins_total"].astype(int)
    table["préparation (ms)"] = 1000.0 * table["preparation_seconds"]
    table["clone chaîne (µs)"] = 1.0e6 * table["chain_clone_seconds"]
    table["fixe (ms/éval.)"] = 1000.0 * table["fixed_parameters_seconds_per_evaluation"]
    table["variable (ms/éval.)"] = (
        1000.0 * table["varying_parameters_seconds_per_evaluation"]
    )
    table["setter (µs/éval.)"] = (
        1.0e6 * table["parameter_update_seconds_per_evaluation"]
    )
    table["1 000 variables (s)"] = table["varying_parameters_seconds_1000_evaluations"]
    columns = [
        "mu (an)",
        "traceurs",
        "bins préparés",
        "préparation (ms)",
        "clone chaîne (µs)",
        "fixe (ms/éval.)",
        "variable (ms/éval.)",
        "setter (µs/éval.)",
        "1 000 variables (s)",
    ]
    return table.loc[:, columns].round(6)


def _same_tolerance_report_table(
    comparison: pd.DataFrame,
    *,
    scale: float,
) -> pd.DataFrame:
    """Return one readable same-tolerance comparison for the focus scale."""

    selected = comparison.loc[comparison["scale_years"] == scale].copy()
    selected["tolérance relative"] = selected["target_maximum_relative_error"].map(
        lambda value: f"{value:g}"
    )
    selected["PyAges (ms/éval.)"] = 1000.0 * selected["pyages_seconds_per_evaluation"]
    selected["adaptatif (ms/éval.)"] = (
        1000.0 * selected["adaptive_seconds_per_evaluation"]
    )
    selected["adaptatif/PyAges"] = selected["adaptive_to_pyages_time_ratio"]
    selected["erreur adaptative observée"] = selected[
        "adaptive_observed_maximum_absolute_relative_error"
    ].map(lambda value: f"{value:.3g}")
    selected["appels adaptatifs moyens"] = selected[
        "adaptive_integrand_evaluations_mean"
    ]
    selected["N Simpson"] = selected["estimated_required_intervals"].map(
        _format_large_count
    )
    selected["Simpson (ms/éval.)"] = (
        1000.0 * selected["projected_seconds_per_evaluation"]
    )
    selected["Simpson/PyAges"] = selected["simpson_to_pyages_time_ratio"]
    columns = [
        "tolérance relative",
        "PyAges (ms/éval.)",
        "adaptatif (ms/éval.)",
        "adaptatif/PyAges",
        "erreur adaptative observée",
        "appels adaptatifs moyens",
        "N Simpson",
        "Simpson (ms/éval.)",
        "Simpson/PyAges",
    ]
    return selected.loc[:, columns].round(4)


def _time_curve_report_table(summary: pd.DataFrame) -> pd.DataFrame:
    """Return the accuracy and roughness diagnostics of the CFC chronology."""

    table = summary.copy()
    table["méthode"] = table["method"].map(_method_label)
    table["erreur relative max (%)"] = 100.0 * table["maximum_absolute_relative_error"]
    table["seconde différence max (pptv)"] = table["maximum_absolute_second_difference"]
    return table.loc[
        :,
        [
            "méthode",
            "erreur relative max (%)",
            "seconde différence max (pptv)",
        ],
    ].round(6)


def _campaign_projection_table(
    comparison: pd.DataFrame,
    pyages_hot_path: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Project four-tracer forward work onto the audited proposal population."""

    selected = comparison.loc[
        comparison["scale_years"] == config.figure_focus_scale
    ].copy()
    four_trace = pyages_hot_path.loc[
        (pyages_hot_path["scale_years"] == config.figure_focus_scale)
        & (pyages_hot_path["tracer_count"] == 4)
    ].iloc[0]
    proposals = config.comparison_campaign_proposals
    pyages_hours = (
        proposals
        * float(four_trace["varying_parameters_seconds_per_evaluation"])
        / 3600.0
    )
    selected["tolérance"] = selected["target_maximum_relative_error"].map(
        lambda value: f"{value:g}"
    )
    selected["PyAges 4 traceurs (h)"] = pyages_hours
    selected["adaptatif 4 traceurs (h)"] = (
        proposals * 4.0 * selected["adaptive_seconds_per_evaluation"] / 3600.0
    )
    selected["Simpson 4 traceurs (h)"] = (
        proposals * 4.0 * selected["projected_seconds_per_evaluation"] / 3600.0
    )
    return selected.loc[
        :,
        [
            "tolérance",
            "PyAges 4 traceurs (h)",
            "adaptatif 4 traceurs (h)",
            "Simpson 4 traceurs (h)",
        ],
    ].round(3)


def build_report(
    *,
    output: Path,
    config: ExperimentConfig,
    summary: pd.DataFrame,
    timings: pd.DataFrame,
    cfc_metadata: dict[str, float | int],
    simpson_convergence: pd.DataFrame,
    simpson_requirements: pd.DataFrame,
    simpson_cost_probe: pd.DataFrame,
    pyages_hot_path: pd.DataFrame,
    adaptive_tolerance_timings: pd.DataFrame,
    same_tolerance_costs: pd.DataFrame,
    time_curve_summary: pd.DataFrame,
) -> str:
    """Write the French report for accuracy, resolution, and prepared costs."""

    affine_table, cfc_table, timing_table = _report_tables(summary, timings)
    requirement_table = _simpson_requirement_report_table(simpson_requirements)
    hot_path_table = _pyages_hot_path_report_table(pyages_hot_path)
    same_tolerance_table = _same_tolerance_report_table(
        same_tolerance_costs,
        scale=config.figure_focus_scale,
    )
    time_curve_table = _time_curve_report_table(time_curve_summary)
    campaign_table = _campaign_projection_table(
        same_tolerance_costs,
        pyages_hot_path,
        config,
    )
    cfc_methods = summary.loc[summary["case"] == "cfc11_2010"]
    pyages_max = float(
        cfc_methods.loc[
            cfc_methods["method"] == "pyages_cdf_pfm",
            "maximum_absolute_relative_error",
        ].max()
    )
    simpson_max = float(
        cfc_methods.loc[
            cfc_methods["method"].str.startswith("simpson_"),
            "maximum_absolute_relative_error",
        ].max()
    )
    adaptive_timings = timings.loc[timings["method"] == "adaptive_quadrature"]
    minimum_speed_ratio = float(adaptive_timings["speed_ratio_vs_pyages"].min())
    maximum_speed_ratio = float(adaptive_timings["speed_ratio_vs_pyages"].max())
    adaptive_mean_min = float(adaptive_timings["integrand_evaluations_mean"].min())
    adaptive_mean_max = float(adaptive_timings["integrand_evaluations_mean"].max())
    adaptive_count_max = int(adaptive_timings["integrand_evaluations_maximum"].max())
    upper_age = float(cfc_metadata["upper_age_years"])
    pyages_bins = int(cfc_metadata["pyages_bins"])
    pyages_edges = pyages_bins + 1
    regular_spacings = ", ".join(
        f"N={value}: Δt={upper_age / value:g} an" for value in config.regular_intervals
    )
    focus_requirements = simpson_requirements.loc[
        simpson_requirements["scale_years"] == config.figure_focus_scale
    ].set_index("target_maximum_relative_error")
    one_percent_n = int(focus_requirements.loc[1.0e-2, "estimated_required_intervals"])
    tenth_percent_n = int(
        focus_requirements.loc[1.0e-3, "estimated_required_intervals"]
    )
    hundredth_percent_n = int(
        focus_requirements.loc[1.0e-4, "estimated_required_intervals"]
    )
    adaptive_precision_n = int(
        focus_requirements.loc[1.0e-10, "estimated_required_intervals"]
    )
    narrow = simpson_convergence.loc[
        simpson_convergence["intervals"].isin(config.regular_intervals)
        & simpson_convergence["scale_years"].isin((0.02, 0.05, 0.1))
    ].copy()
    narrow["erreur max (%)"] = 100.0 * narrow["maximum_absolute_relative_error"]
    narrow["mu (an)"] = narrow["scale_years"]
    narrow["N"] = narrow["intervals"].astype(int)
    narrow_table = narrow.loc[:, ["mu (an)", "N", "erreur max (%)"]].round(4)
    probe_intervals = int(simpson_cost_probe["probe_intervals"].iloc[0])
    fine_convergence = (
        simpson_convergence.sort_values("intervals")
        .groupby("scale_years", sort=False)
        .tail(4)
    )
    simpson_error_coefficients = (
        fine_convergence["maximum_absolute_relative_error"]
        * fine_convergence["intervals"]
        * fine_convergence["scale_years"]
    )
    simpson_error_coefficient = float(np.median(simpson_error_coefficients))
    simpson_error_coefficient_q10 = float(np.quantile(simpson_error_coefficients, 0.1))
    simpson_error_coefficient_q90 = float(np.quantile(simpson_error_coefficients, 0.9))
    simpson_seconds_per_ordinate = float(
        simpson_cost_probe["seconds_per_pdf_ordinate"].median()
    )
    simpson_time_coefficient = simpson_error_coefficient * simpson_seconds_per_ordinate
    adaptive_seconds_per_call = float(
        np.median(
            adaptive_tolerance_timings["median_seconds_per_evaluation"]
            / adaptive_tolerance_timings["integrand_evaluations_mean"]
        )
    )
    pyages_one_trace_median = float(
        pyages_hot_path.loc[
            pyages_hot_path["tracer_count"] == 1,
            "varying_parameters_seconds_per_evaluation",
        ].median()
    )
    pyages_four_trace_median = float(
        pyages_hot_path.loc[
            pyages_hot_path["tracer_count"] == 4,
            "varying_parameters_seconds_per_evaluation",
        ].median()
    )
    focus_costs = same_tolerance_costs.loc[
        same_tolerance_costs["scale_years"] == config.figure_focus_scale
    ].set_index("target_maximum_relative_error")
    focus_adaptive_ratio = float(
        focus_costs.loc[1.0e-10, "adaptive_to_pyages_time_ratio"]
    )
    focus_simpson_ratios = {
        tolerance: float(focus_costs.loc[tolerance, "simpson_to_pyages_time_ratio"])
        for tolerance in (1.0e-2, 1.0e-3, 1.0e-4, 1.0e-10)
    }
    curve_indexed = time_curve_summary.set_index("method")
    time_curve_pyages_error = float(
        curve_indexed.loc["pyages_cdf_pfm", "maximum_absolute_relative_error"]
    )
    time_curve_simpson_max = float(
        curve_indexed.loc[
            curve_indexed.index.to_series().str.startswith("simpson_"),
            "maximum_absolute_relative_error",
        ].max()
    )
    verdict = (
        "PASS — les cas ciblés exposent l’aliasing de la grille régulière, "
        "tandis que PyAges reste cohérent avec la référence adaptative indépendante."
        if simpson_max > 0.1 and pyages_max < 2.0e-4
        else "REVIEW — les deux seuils démonstratifs prédéclarés ne sont pas atteints."
    )
    text = f"""# Benchmark de discrétisation de l’exponentielle shiftée

## Verdict

**{verdict}**

Le chronométrage a été repris sur le chemin chaud réellement utilisé en
calibration : construction et lecture des traceurs hors boucle, `prepare()` une
seule fois, partage des grilles et noyaux immuables par `clone_prepared()`, puis
`set_param_from_array()` et convolution à chaque proposition. Le coût du réglage
des paramètres est donc inclus. Les identités des grilles et des noyaux restent
inchangées pendant tous les appels et aucune histoire de traceur n’est recalculée.

Pour `mu={config.figure_focus_scale:g}` an, Simpson régulier demande dans ce test
environ **{_format_large_count(one_percent_n)} intervalles pour 1 %**,
**{_format_large_count(tenth_percent_n)} pour 0,1 %** et
**{_format_large_count(hundredth_percent_n)} pour 0,01 %** d’erreur maximale sur
les phases testées. Atteindre la tolérance relative `1e-10` de la référence
adaptative demanderait par extrapolation d’ordre 1 environ
**{_format_large_count(adaptive_precision_n)} intervalles** : ce n’est plus une
stratégie matériellement compétitive. Cette extrapolation n’est pas présentée
comme une mesure directe.

Sur le balayage CFC-11, l’écart relatif absolu maximal de PyAges est
`{pyages_max:.6g}`, contre `{simpson_max:.6g}`
(`{100.0 * simpson_max:.1f} %`) pour N=200 ou N=1000. Sur cette machine, la
quadrature adaptative coûte entre `{minimum_speed_ratio:.2f}×` et
`{maximum_speed_ratio:.2f}×` le temps de l’évaluation PyAges préparée à un
traceur.

## Relation empirique entre précision et temps

![Rapports de temps à tolérance commune](figures/figure6_same_tolerance_speed_ratio.png)

Sur les résolutions fines testées, Simpson suit très précisément la loi

`erreur_max ≈ A / (mu × N)`, avec `A={simpson_error_coefficient:.3g} an`
(quantiles 10–90 % : `{simpson_error_coefficient_q10:.3g}`–
`{simpson_error_coefficient_q90:.3g}`).

Ce comportement d’ordre 1 vient du front mobile du support. Avec le débit
mesuré de `{1.0e9 * simpson_seconds_per_ordinate:.3g} ns` par ordonnée, on
obtient la loi de coût favorable

`temps_Simpson ≈ {simpson_time_coefficient:.3g} / (mu × tolérance) s`

par traceur et par proposition. Le coût augmente donc inversement à la largeur
du pic et à la tolérance demandée. PyAges ne suit pas cette divergence : son
temps médian préparé est `{1000.0 * pyages_one_trace_median:.3g} ms` pour un
traceur et `{1000.0 * pyages_four_trace_median:.3g} ms` pour quatre traceurs sur
les `mu` testés. L’adaptatif suit plutôt
`temps_adaptatif ≈ {1.0e6 * adaptive_seconds_per_call:.3g} µs × nombre_appels`.
Ses nœuds et subdivisions sont reconstruits à chaque proposition ; seule la
chronologie interpolée est réutilisée.

### Comparaison à tolérance demandée commune, `mu={config.figure_focus_scale:g}` an

{_markdown_table(same_tolerance_table)}

À `1e-10`, l’adaptatif est ici `{focus_adaptive_ratio:.2f}×` plus coûteux que le
chemin PyAges de calibration à un traceur. Pour Simpson, les rapports sont
`{focus_simpson_ratios[1.0e-2]:.2f}×`,
`{focus_simpson_ratios[1.0e-3]:.2f}×`,
`{focus_simpson_ratios[1.0e-4]:.2f}×` et
`{focus_simpson_ratios[1.0e-10]:.3g}×` aux tolérances respectives `1e-2`,
`1e-3`, `1e-4` et `1e-10`. Les temps adaptatifs de chaque ligne ont été
remesurés avec la tolérance correspondante : il ne s’agit pas du temps à
`1e-10` recopié sur les tolérances plus lâches.

### Projection sur les 44 343 000 propositions de la campagne auditée

{_markdown_table(campaign_table)}

Cette projection suppose quatre convolutions CFC-11 indépendantes et un coût
linéaire en nombre de traceurs. Elle sert à donner l’ordre de grandeur du gain,
pas à reconstruire les `101,45 h` réellement observées : la campagne mélange
des traceurs, des LPM simples et composites, ainsi que tout le travail du
sampler. Elle montre néanmoins pourquoi un surcoût de quelques millisecondes par
proposition devient rapidement plusieurs dizaines ou centaines d’heures.

## Symptôme sur une courbe forward CFC

![Courbe temporelle CFC-11](figures/figure5_cfc11_time_curve_aliasing.png)

La figure applique une distribution fixe (`mu={config.time_curve_scale:g}` an,
`shift={config.time_curve_shift:g}` an) au vecteur de réponses CFC-11 entre
`{config.time_curve_date_min:g}` et `{config.time_curve_date_max:g}`. La courbe
adaptative est lisse et PyAges la recouvre avec une erreur relative maximale de
`{time_curve_pyages_error:.3g}`. À l’inverse, la grille Simpson régulière atteint
jusqu’à `{100.0 * time_curve_simpson_max:.1f} %` d’erreur et transforme la
chronologie en oscillations artificielles. Quand la date change, la borne d’âge
et le pas de la grille régulière changent aussi ; le pic étroit traverse donc
successivement les phases de grille défavorables déjà observées dans le
balayage des paramètres.

{_markdown_table(time_curve_table)}

## Résolution nécessaire pour Simpson

![Convergence de Simpson](figures/figure4_simpson_resolution_requirement.png)

Pour chaque couple `(mu, N)`, l’erreur publiée est le maximum sur
`{config.simpson_anchor_count}` positions et `{config.simpson_phase_count}`
phases par pas de grille. La référence est l’intégrale fermée de la réponse
CFC-11 affine par morceaux : elle n’ajoute donc pas d’erreur de quadrature. Le
front mobile du support produit une convergence globale d’ordre 1, malgré
l’ordre formel supérieur de Simpson sur une intégrande lisse et fixe.

{_markdown_table(requirement_table)}

Les lignes « mesuré » donnent le premier N de la grille d’essais qui passe le
seuil, avec le dernier N qui échoue. Les lignes `1e-10` dépassent les
{_format_large_count(max(config.simpson_convergence_intervals))} intervalles
effectivement testés ; elles utilisent la médiane de `N × erreur` sur les quatre
résolutions les plus fines. Le temps projeté part du débit mesuré après
préparation sur N={_format_large_count(probe_intervals)}. La mémoire indiquée est
un minimum pour seulement trois vecteurs `float64` ; elle n’inclut ni temporaires
ni allocations Python.

### Cas très étroits

{_markdown_table(narrow_table)}

Les valeurs de `mu=0,02` et `0,05` an confirment que N=200 et N=1000 deviennent
encore moins fiables. Le critère utile n’est pas N seul, mais le rapport entre le
pas `Δt` et la largeur `mu`, ainsi que la phase du front par rapport aux nœuds.

## Coût préparé de PyAges

{_markdown_table(hot_path_table)}

Deux scénarios sont mesurés : un traceur CFC-11 et le groupe de production
`cfc11, cfc12, cfc113, sf6`. « fixe » reproduit le test historique où les mêmes
paramètres sont reconvolués ; « variable » est le coût pertinent pour une
simulation ou une calibration, car chaque appel valide et installe un nouveau
couple `(mu, shift)`. Le temps du setter est aussi isolé : la différence restante
vient de la convolution, pas d’une préparation cachée. Chaque ligne est la
médiane de `{config.pyages_hot_path_repeat}` répétitions de
`{config.pyages_hot_path_evaluation_count}` évaluations. La préparation et le
clone de chaîne sont payés une fois, hors de la boucle des propositions.

## Comparaison des opérateurs à faible N

![Coût des évaluations répétées](figures/figure3a_repeated_evaluation_cost.png)

{_markdown_table(timing_table)}

La préparation est comptée séparément pour chaque méthode. Simpson réutilise les
âges, les réponses du traceur et les poids ; chaque proposition ne recalcule que
les ordonnées de PDF et leur produit scalaire. PyAges réutilise sa grille de
traceur et son noyau d’intégration ; chaque proposition calcule vectoriellement
la CDF et le premier moment partiel, puis somme les contributions des bins.
L’adaptatif réutilise la chronologie interpolée mais doit réévaluer et subdiviser
l’intégrale scalaire à chaque proposition.

- Simpson N=200 et N=1000 utilisent 201 et 1 001 ordonnées de PDF ;
- PyAges utilise `{pyages_edges}` bords, soit `{2 * pyages_edges}` ordonnées
  cumulatives, pour `{pyages_bins}` bins ;
- l’adaptatif effectue ici en moyenne `{adaptive_mean_min:.0f}` à
  `{adaptive_mean_max:.0f}` appels d’intégrande par convolution, avec un maximum
  observé de `{adaptive_count_max}`.

Ces comptes ne sont pas des opérations élémentaires équivalentes. N=200 ou
N=1000 est très rapide précisément parce que la précision n’est pas comparable
sur les pics étroits. Le tableau de résolution ci-dessus est celui qu’il faut
utiliser pour comparer les coûts à précision donnée.

## Exactitude des balayages principaux

### Cas affine synthétique

{_markdown_table(affine_table)}

### CFC-11 en 2010

{_markdown_table(cfc_table)}

## Figure recommandée pour l’article

![Oscillations de concentration CFC-11](figures/figure2a_cfc11_concentration_aliasing.png)

`figure2a_cfc11_concentration_aliasing` reste la figure autonome recommandée :
elle montre directement l’accord PyAges–adaptatif et les oscillations de Simpson
pour `mu={config.figure_focus_scale:g}` an. `figure4` documente séparément le
nombre de pas requis, `figure5` montre le symptôme sur une chronologie CFC et
`figure6` donne directement le rapport de temps à tolérance commune.

## Protocole

- échelles exponentielles : `{", ".join(f"{value:g}" for value in config.scales)}` an ;
- shift : `{config.shift_min:g}`–`{config.shift_max:g}` an sur
  `{config.shift_count}` positions pour les figures ;
- Simpson illustratif : `{", ".join(str(value) for value in config.regular_intervals)}`
  intervalles (`{regular_spacings}`) ;
- référence adaptative : coordonnée normalisée `x=(age-shift)/mu`, ruptures de
  chronologie explicites, `epsrel={config.adaptive_relative_tolerance:g}` et
  `epsabs={config.adaptive_absolute_tolerance:g}` ;
- probabilité maximale de queue omise : `{config.adaptive_tail_probability:g}` ;
- date d’observation CFC-11 : `{config.observation_date:g}` ;
- grille traceur PyAges : `{pyages_bins}` bins, préparée une fois.

## Autres distributions à tester

Les meilleurs compléments sont une uniforme étroite (deux fronts de support),
une bêta bornée avec `alpha=beta` élevés (pic lisse intérieur), une inverse
gaussienne shiftée à faible `sigma`, et une lognormale à faible `sigma`. Elles
permettent de séparer trois causes : front discontinu, pic lisse très étroit et
asymétrie. Gamma et Weibull peuvent aussi se concentrer, mais exigent des
paramètres de forme plus extrêmes. Une Dirac n’est pas adaptée à ce test :
PyAges la traite analytiquement comme une masse ponctuelle.

## Portée et limites

- Les temps absolus décrivent cette machine ; les rapports et les ordres de
  grandeur sont plus transportables que les millisecondes.
- Les projections de Simpson supposent un coût linéaire en N et sont des bornes
  favorables : les très grands vecteurs subiront aussi la hiérarchie mémoire.
- Le test isole l’opérateur direct préparé ; il ne mesure ni MCMC, ni E/S, ni
  diagnostics, ni orchestration du workflow complet.
- La référence adaptative exploite le support shifté connu et les ruptures de
  chronologie : c’est un comparateur fort, pas une implémentation naïve.

## Reproduction

```powershell
python -m scripts.qualification.benchmark_shifted_exponential_discretization `
  --output results/shifted_exponential_discretization
```

Les preuves lisibles par machine sont `analytical_sweep.csv`, `cfc11_sweep.csv`,
`cfc11_time_curve.csv`, `cfc11_time_curve_summary.csv`,
`regularity_summary.csv`, `timing_summary.csv`,
`adaptive_tolerance_timings.csv`, `pyages_hot_path_audit.csv`,
`simpson_convergence.csv`, `simpson_requirements.csv`,
`simpson_cost_probe.csv`, `same_tolerance_costs.csv`, `summary.json` et
`manifest.json`.
"""
    (output / "REPORT.md").write_text(text, encoding="utf-8", newline="\n")
    return text


# Provenance, artifact orchestration, and command-line interface


def _sha256(path: Path) -> str:
    """Return a hexadecimal SHA-256 digest for provenance records."""

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_value(*args: str) -> str:
    """Return one best-effort Git value without making repository changes."""

    try:
        return subprocess.run(
            ["git", *args],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unavailable"


def write_manifest(output: Path, config: ExperimentConfig) -> None:
    """Write code, input, environment, and Git provenance for the run."""

    script = Path(__file__).resolve()
    inputs = [
        ROOT / "data_core" / "data_tracer" / "cfc11" / "cfc11.yaml",
        ROOT / "data_core" / "data_tracer" / "cfc11" / "recharge.csv",
        ROOT / "data_core" / "data_lpm" / "exp_shifted" / "params.yaml",
    ]
    manifest = {
        "schema_version": 1,
        "created_local": pd.Timestamp.now(tz="Europe/Paris").isoformat(),
        "config": asdict(config),
        "git": {
            "head": _git_value("rev-parse", "HEAD"),
            "status_short": _git_value("status", "--short"),
        },
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "code": {script.relative_to(ROOT).as_posix(): _sha256(script)},
        "inputs": {
            path.relative_to(ROOT).as_posix(): _sha256(path)
            for path in inputs
            if path.is_file()
        },
        "artifacts": [
            "REPORT.md",
            "analytical_sweep.csv",
            "cfc11_sweep.csv",
            "cfc11_time_curve.csv",
            "cfc11_time_curve_summary.csv",
            "regularity_summary.csv",
            "timing_summary.csv",
            "adaptive_tolerance_timings.csv",
            "pyages_hot_path_audit.csv",
            "simpson_convergence.csv",
            "simpson_requirements.csv",
            "simpson_cost_probe.csv",
            "same_tolerance_costs.csv",
            "summary.json",
            "figures/figure1_affine_regular_grid_aliasing.pdf",
            "figures/figure1_affine_regular_grid_aliasing.png",
            "figures/figure1a_affine_concentration_aliasing.pdf",
            "figures/figure1a_affine_concentration_aliasing.png",
            "figures/figure1b_affine_grid_phase.pdf",
            "figures/figure1b_affine_grid_phase.png",
            "figures/figure1c_affine_width_sensitivity.pdf",
            "figures/figure1c_affine_width_sensitivity.png",
            "figures/figure2_cfc11_prediction_regularity.pdf",
            "figures/figure2_cfc11_prediction_regularity.png",
            "figures/figure2a_cfc11_concentration_aliasing.pdf",
            "figures/figure2a_cfc11_concentration_aliasing.png",
            "figures/figure2b_cfc11_residual_regularity.pdf",
            "figures/figure2b_cfc11_residual_regularity.png",
            "figures/figure2c_cfc11_accuracy_envelope.pdf",
            "figures/figure2c_cfc11_accuracy_envelope.png",
            "figures/figure3_repeated_evaluation_cost.pdf",
            "figures/figure3_repeated_evaluation_cost.png",
            "figures/figure3a_repeated_evaluation_cost.pdf",
            "figures/figure3a_repeated_evaluation_cost.png",
            "figures/figure3b_relative_evaluation_cost.pdf",
            "figures/figure3b_relative_evaluation_cost.png",
            "figures/figure4_simpson_resolution_requirement.pdf",
            "figures/figure4_simpson_resolution_requirement.png",
            "figures/figure5_cfc11_time_curve_aliasing.pdf",
            "figures/figure5_cfc11_time_curve_aliasing.png",
            "figures/figure6_same_tolerance_speed_ratio.pdf",
            "figures/figure6_same_tolerance_speed_ratio.png",
        ],
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def run_experiment(
    output: Path,
    config: ExperimentConfig,
) -> dict[str, Any]:
    """Run all cases, write machine-readable evidence, figures, and report."""

    config.validate()
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    print("Running analytic affine case", flush=True)
    analytical = run_affine_case(config)
    analytical.to_csv(output / "analytical_sweep.csv", index=False)

    cfc, cfc_metadata, response = run_cfc11_case(config)
    cfc.to_csv(output / "cfc11_sweep.csv", index=False)
    print("Generating a fixed-distribution CFC-11 time curve", flush=True)
    time_curve, time_curve_summary = run_cfc11_time_curve(config)
    time_curve.to_csv(output / "cfc11_time_curve.csv", index=False)
    time_curve_summary.to_csv(output / "cfc11_time_curve_summary.csv", index=False)
    combined = pd.concat((analytical, cfc), ignore_index=True)
    regularity = summarize_regularity(combined)
    regularity.to_csv(output / "regularity_summary.csv", index=False)

    timings = run_timings(config, response)
    timings.to_csv(output / "timing_summary.csv", index=False)
    print("Timing adaptive quadrature at matched tolerances", flush=True)
    adaptive_tolerance_timings = run_adaptive_tolerance_timings(config, response)
    adaptive_tolerance_timings.to_csv(
        output / "adaptive_tolerance_timings.csv", index=False
    )

    print("Auditing the prepared PyAges calibration hot path", flush=True)
    pyages_hot_path = run_pyages_hot_path_audit(config)
    pyages_hot_path.to_csv(output / "pyages_hot_path_audit.csv", index=False)

    simpson_convergence, simpson_requirements = run_simpson_convergence(
        config,
        response,
    )
    simpson_convergence.to_csv(output / "simpson_convergence.csv", index=False)
    print("Timing a large prepared Simpson grid", flush=True)
    simpson_cost_probe = run_simpson_cost_probe(config, response)
    simpson_cost_probe.to_csv(output / "simpson_cost_probe.csv", index=False)
    simpson_requirements = attach_simpson_cost_estimates(
        simpson_requirements,
        simpson_cost_probe,
    )
    simpson_requirements.to_csv(output / "simpson_requirements.csv", index=False)
    same_tolerance_costs = build_same_tolerance_costs(
        simpson_requirements,
        adaptive_tolerance_timings,
        pyages_hot_path,
    )
    same_tolerance_costs.to_csv(output / "same_tolerance_costs.csv", index=False)

    print("Rendering publication figures", flush=True)
    plot_affine_case(analytical, regularity, figures, config)
    plot_affine_panels(analytical, regularity, figures, config)
    plot_cfc11_case(cfc, regularity, figures, config)
    plot_cfc11_panels(cfc, regularity, figures, config)
    plot_timings(timings, figures, config)
    plot_simpson_convergence(simpson_convergence, figures, config)
    plot_cfc11_time_curve(time_curve, figures, config)
    plot_same_tolerance_speed_ratios(same_tolerance_costs, figures, config)

    pyages_cfc = regularity.loc[
        (regularity["case"] == "cfc11_2010")
        & (regularity["method"] == "pyages_cdf_pfm")
    ]
    regular_cfc = regularity.loc[
        (regularity["case"] == "cfc11_2010")
        & regularity["method"].str.startswith("simpson_")
    ]
    adaptive_timing = timings.loc[timings["method"] == "adaptive_quadrature"]
    focus_requirements = simpson_requirements.loc[
        simpson_requirements["scale_years"] == config.figure_focus_scale
    ]
    summary = {
        "status": "PASS"
        if float(regular_cfc["maximum_absolute_relative_error"].max()) > 0.1
        and float(pyages_cfc["maximum_absolute_relative_error"].max()) < 2.0e-4
        else "REVIEW",
        "cfc11_pyages_maximum_absolute_relative_error": float(
            pyages_cfc["maximum_absolute_relative_error"].max()
        ),
        "cfc11_regular_simpson_maximum_absolute_relative_error": float(
            regular_cfc["maximum_absolute_relative_error"].max()
        ),
        "adaptive_to_pyages_speed_ratio_minimum": float(
            adaptive_timing["speed_ratio_vs_pyages"].min()
        ),
        "adaptive_to_pyages_speed_ratio_maximum": float(
            adaptive_timing["speed_ratio_vs_pyages"].max()
        ),
        "simpson_focus_scale_requirements": {
            f"relative_error_{row.target_maximum_relative_error:g}": int(
                row.estimated_required_intervals
            )
            for row in focus_requirements.itertuples(index=False)
        },
        "pyages_prepared_hot_path": {
            str(int(row.tracer_count)): {
                "tracers": row.tracers,
                "preparation_seconds": float(row.preparation_seconds),
                "varying_parameters_seconds_per_evaluation": float(
                    row.varying_parameters_seconds_per_evaluation
                ),
                "varying_parameters_seconds_1000_evaluations": float(
                    row.varying_parameters_seconds_1000_evaluations
                ),
            }
            for row in pyages_hot_path.loc[
                pyages_hot_path["scale_years"] == config.figure_focus_scale
            ].itertuples(index=False)
        },
        "same_tolerance_focus_scale": {
            f"relative_error_{row.target_maximum_relative_error:g}": {
                "simpson_to_pyages_time_ratio": float(row.simpson_to_pyages_time_ratio),
                "adaptive_to_pyages_time_ratio": float(
                    row.adaptive_to_pyages_time_ratio
                ),
            }
            for row in same_tolerance_costs.loc[
                same_tolerance_costs["scale_years"] == config.figure_focus_scale
            ].itertuples(index=False)
        },
        "cfc11_time_curve": {
            str(row["method"]): {
                "maximum_absolute_relative_error": float(
                    row["maximum_absolute_relative_error"]
                ),
                "maximum_absolute_second_difference": float(
                    row["maximum_absolute_second_difference"]
                ),
            }
            for row in time_curve_summary.to_dict(orient="records")
        },
        "cfc11": cfc_metadata,
        "config": asdict(config),
    }
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    build_report(
        output=output,
        config=config,
        summary=regularity,
        timings=timings,
        cfc_metadata=cfc_metadata,
        simpson_convergence=simpson_convergence,
        simpson_requirements=simpson_requirements,
        simpson_cost_probe=simpson_cost_probe,
        pyages_hot_path=pyages_hot_path,
        adaptive_tolerance_timings=adaptive_tolerance_timings,
        same_tolerance_costs=same_tolerance_costs,
        time_curve_summary=time_curve_summary,
    )
    write_manifest(output, config)
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    """Parse command-line options and run the complete targeted benchmark."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--quick",
        action="store_true",
        help="run the reduced contract-test matrix",
    )
    parser.add_argument(
        "--timing-repeat",
        type=int,
        help="override the number of timing repetitions",
    )
    args = parser.parse_args(argv)
    config = ExperimentConfig.quick() if args.quick else ExperimentConfig()
    if args.timing_repeat is not None:
        config = ExperimentConfig(
            **{**asdict(config), "timing_repeat": args.timing_repeat}
        )
    summary = run_experiment(args.output, config)
    print(json.dumps(summary, indent=2, sort_keys=True), flush=True)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
