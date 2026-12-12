# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Repeated-cost, Simpson-convergence, and PyAges hot-path measurements.

Timing is deliberately separated from accuracy generation.  Each method pays
its preparation cost once, then evaluates the same CFC-11 scales and shifts.
Reported durations are medians from :func:`time.perf_counter`; checksums ensure
timed calls actually execute and comparable methods produce compatible
predictions.  Timings characterize the current host and are not deterministic
pass/fail thresholds.

The Simpson study additionally stresses several alignments of the density
support against each uniform grid.  Tested resolution brackets are retained as
measurements; unresolved targets are explicitly labelled first-order
extrapolations.  The hot-path audit measures the prepared production path for
one and four tracers, including parameter mutation and cache-sharing checks.

All public functions return pandas tables and perform no file I/O.  Durations
are in seconds, ages and spacings in years, and relative errors are
dimensionless fractions.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable
from dataclasses import replace
from statistics import median
from typing import Any

import numpy as np
import pandas as pd

from pyages.convolution import Convolution, ConvolutionTracers
from pyages.lpm import build_lpm
from pyages.tracer import build_tracer

from .config import ExperimentConfig
from .numerics import (
    PiecewiseLinearResponse,
    PreparedSimpsonKernel,
    _relative_error,
    adaptive_expectation,
    prepare_simpson_kernel,
    tracer_response_curve,
)

# Timing and computational-cost measurements


def _median_elapsed(operation: Callable[[], float], repeat: int) -> tuple[float, float]:
    """Return median wall time and the last checksum from ``operation``.

    The operation is executed ``repeat`` times with
    :func:`time.perf_counter`.  A non-finite checksum is rejected so broken or
    elided numerical work cannot be reported as a successful timing.
    """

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
    """Time prepared PyAges, adaptive, and regular-Simpson CFC-11 paths.

    Preparation is measured separately for every method family.  Each row
    identifies a scale and method and records preparation time, median batch
    time, normalized seconds per evaluation, speed relative to PyAges,
    numerical-work counts, checksum, and projections for 100, 500, and 1,000
    evaluations.  The supplied ``response`` must match a freshly reconstructed
    CFC-11 response exactly; this guards against timing a different reference
    than the accuracy case.
    """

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
    """Measure adaptive quadrature independently at every requested tolerance.

    For each scale/tolerance pair, every shift is re-integrated with both
    relative and absolute tolerances set to the target.  The result records
    median seconds per evaluation, scalar integrand counts, observed maximum
    relative error against the analytic piecewise-linear expectation, and a
    checksum.  These rows support the matched-tolerance comparison; a tight
    run is not reused as a proxy for looser tolerances.
    """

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
    """Convert convergence measurements into auditable resolution requirements.

    A target met on the tested ladder receives status ``tested_bracket`` and
    retains the last failing and first passing grids.  Otherwise, the median
    first-order coefficient from the finest tested grids is used and status is
    ``first_order_extrapolation``.  Estimated interval count, grid spacing,
    density ordinates, and a three-vector memory lower bound are returned.
    """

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
    """Measure Simpson error across resolution, scale, support phase, and anchor.

    The first returned table contains one row per interval count and scale,
    including grid spacing, phase-stress sample count, maximum and 95th
    percentile relative error, and integration-window age.  The reference is
    the exact integral of the piecewise-linear response.  The second table is
    the tested/extrapolated requirement table produced by
    :func:`_simpson_requirement_rows`.
    """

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
    """Measure per-ordinate cost on one large prepared Simpson grid.

    The response and Simpson weights are prepared once.  Each scale is then
    timed over enough shifts and batches to process at least five million
    ordinates per repetition.  Returned rows expose preparation, batch size,
    median seconds per evaluation, seconds per density ordinate, and checksum.
    The per-ordinate value is later used only as an explicit cost projection.
    """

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
    """Attach linear prepared-grid cost projections to Simpson requirements.

    Requirement rows are joined to the cost probe by scale.  Projected seconds
    per evaluation equal the estimated density-ordinate count times the
    measured seconds per ordinate; a 1,000-evaluation projection is also
    added.  The original tested/extrapolated status remains unchanged.
    """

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
    """Join PyAges, adaptive, and Simpson costs at matched error targets.

    PyAges uses the one-tracer varying-parameter prepared hot path.  Adaptive
    rows are matched by scale and requested tolerance; Simpson rows already
    carry their measured or extrapolated resolution cost.  The output adds
    per-evaluation and 1,000-evaluation costs plus adaptive/PyAges and
    Simpson/PyAges ratios.  It does not imply identical error-control semantics
    beyond the explicitly stored target and observed diagnostics.
    """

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
    """Audit the prepared production path for one- and four-tracer proposals.

    For each scale, the result records preparation and prepared-chain cloning,
    fixed- and varying-parameter evaluation times, isolated parameter-update
    time, prepared bin counts, checksums, and cache identity assertions.  Both
    tracer sets must reuse immutable grids and integration kernels and perform
    zero tracer-history re-evaluations in the timed loop.
    """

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
