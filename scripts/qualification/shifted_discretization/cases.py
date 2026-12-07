# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Accuracy, chronology, and residual-regularity experiment cases.

Two complementary cases isolate different failure modes.  The affine
synthetic tracer has a finite-window closed-form expectation and therefore
tests the integration machinery independently of tracer data.  The CFC-11
case uses the distributed chronology and an independent adaptive reference to
test the production path under realistic interpolation corners.  A third
experiment holds the age distribution fixed while varying observation date to
expose non-physical temporal roughness.

All sweep results use explicit long-form pandas tables.  Ages, dates, scales,
and shifts are in years; concentrations remain in the tracer's native unit;
relative errors are dimensionless signed fractions.  No function in this
module writes files or renders figures.
"""

from __future__ import annotations

import time

import numpy as np
import pandas as pd

from pyages.convolution import Convolution
from pyages.lpm import build_lpm
from pyages.tracer import build_tracer
from pyages.tracer.simple_tracers import SyntheticTracer

from .config import ExperimentConfig
from .numerics import (
    PiecewiseLinearResponse,
    _method_rows,
    _relative_error,
    _set_shifted_parameters,
    adaptive_expectation,
    affine_exact_expectation,
    composite_simpson_sweep,
    prepare_simpson_kernel,
    tracer_response_curve,
)

# Accuracy and regularity experiment cases


def run_affine_case(config: ExperimentConfig) -> pd.DataFrame:
    """Compare three integration paths against the affine closed form.

    For every configured scale and shift, the returned table contains
    ``closed_form``, ``pyages_cdf_pfm``, and one ``simpson_N`` method per
    configured regular grid.  Its columns follow the canonical accuracy schema
    documented by :func:`.numerics._method_rows`.  The finite integration
    window is ``config.affine_upper_age`` and is not renormalized.
    """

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
    """Compare PyAges and regular grids with an adaptive CFC-11 reference.

    Returns ``(sweep, metadata, response)``.  ``sweep`` has the same long-form
    accuracy schema as :func:`run_affine_case`; adaptive values are the
    reference.  ``metadata`` records the physical upper age, PyAges preparation
    time and bin count, adaptive evaluation counts, and the maximum discarded
    tail bound.  ``response`` is the immutable interpolation reused by timing
    and convergence experiments, preventing the reference from being rebuilt
    inconsistently.
    """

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
    """Generate a multi-method CFC-11 chronology for fixed LPM parameters.

    The first returned table has one row per observation date and method.  It
    records the fixed scale and shift, concentration, adaptive reference,
    signed errors, and adaptive function-evaluation count.  The second table
    summarizes each method with its concentration range, maximum relative
    error, and maximum absolute second difference.  That last diagnostic is a
    discrete roughness indicator, not a time derivative.
    """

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
    """Aggregate each case/scale/method accuracy sweep over ordered shifts.

    ``frame`` must follow the canonical long-form accuracy schema.  For every
    group the result reports extrema and the 95th percentile of error, plus
    total variation, the largest first residual jump, and the largest second
    residual difference.  Differences are applied to the error residual—not
    to the physical concentration—so they diagnose numerical grid aliasing.
    """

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
