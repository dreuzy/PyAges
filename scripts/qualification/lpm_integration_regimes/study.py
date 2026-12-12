# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false, reportGeneralTypeIssues=false

"""Accuracy, resolution, and repeated-cost experiments."""

from __future__ import annotations

import math
import time
from collections.abc import Callable
from statistics import median
from typing import Any, cast

import numpy as np
import pandas as pd

from pyages.convolution import Convolution
from pyages.lpm import build_lpm

from .catalog import CaseSpec, parameter_vector, phased_parameters
from .config import ExperimentConfig
from .numerics import (
    FixedMidpointKernel,
    PiecewiseLinearResponse,
    adaptive_expectation,
    describe_case,
    exact_piecewise_expectations,
    prepare_midpoint_kernel,
    relative_error,
)


def _configured_model(case: CaseSpec) -> Any:
    model = build_lpm(case.model)
    vector = parameter_vector(model, case.parameter_mapping())
    model.set_param_from_array(vector)
    return model


def _set_parameters(model: Any, mapping: dict[str, float]) -> None:
    model.set_param_from_array(parameter_vector(model, mapping))


def build_case_table(
    cases: tuple[CaseSpec, ...],
    response: PiecewiseLinearResponse,
) -> pd.DataFrame:
    """Describe every tested state using physical distribution summaries."""
    rows = []
    for case in cases:
        model = _configured_model(case)
        row = describe_case(case, model, response)
        row["inside_default_calibration_range"] = bool(
            model.param_within_calibration_range(case.parameter_mapping())
        )
        rows.append(row)
    frame = pd.DataFrame(rows)
    frame.attrs["upper_age_years"] = response.upper_age
    return frame


def run_accuracy_validation(
    cases: tuple[CaseSpec, ...],
    response: PiecewiseLinearResponse,
    tracer: Any,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Check production and adaptive paths against exact piecewise integration."""
    convolution = Convolution(tracer, config.observation_date)
    convolution.prepare(_configured_model(cases[0]))
    rows: list[dict[str, Any]] = []
    for index, case in enumerate(cases, start=1):
        print(
            f"Accuracy validation {index}/{len(cases)}: {case.case_id}",
            flush=True,
        )
        model = _configured_model(case)
        exact = exact_piecewise_expectations(model, response)["cfc11"]
        production = float(convolution.convolve(model))
        adaptive, evaluations, error_estimate = adaptive_expectation(
            model,
            response,
            relative_tolerance=config.adaptive_relative_tolerance,
            absolute_tolerance=config.adaptive_absolute_tolerance,
            tail_probability=config.adaptive_tail_probability,
        )
        rows.append(
            {
                "case_id": case.case_id,
                "model": case.model,
                "exact_piecewise_concentration": exact,
                "pyages_concentration": production,
                "pyages_absolute_relative_error": relative_error(production, exact),
                "adaptive_concentration": adaptive,
                "adaptive_absolute_relative_error": relative_error(adaptive, exact),
                "adaptive_error_estimate": error_estimate,
                "adaptive_integrand_evaluations": evaluations,
                "prepared_pyages_bins": int(
                    convolution.prepared_grid.edges.size - 1  # type: ignore[union-attr]
                ),
            }
        )
    return pd.DataFrame(rows)


def _phase_fractions(case: CaseSpec, count: int) -> np.ndarray:
    if case.phase_rule == "none":
        return np.array([0.0])
    return np.linspace(0.0, 1.0, count, endpoint=False, dtype=float)


def run_fixed_grid_convergence(
    cases: tuple[CaseSpec, ...],
    response: PiecewiseLinearResponse,
    case_table: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Find worst-phase midpoint-grid errors for three independent responses."""
    models = {case.case_id: _configured_model(case) for case in cases}
    widths = case_table.set_index("case_id")["central_90_width_years"].to_dict()
    rows: list[dict[str, Any]] = []
    for intervals in config.fixed_grid_intervals:
        print(f"Fixed-grid convergence: N={intervals}", flush=True)
        kernel = prepare_midpoint_kernel(response, intervals)
        spacing = response.upper_age / intervals
        for case in cases:
            model = models[case.case_id]
            phase_rows = []
            for phase in _phase_fractions(case, config.phase_count):
                mapping = phased_parameters(case, spacing, float(phase))
                _set_parameters(model, mapping)
                reference = exact_piecewise_expectations(model, response)
                density = np.asarray(model.pdf(kernel.ages), dtype=float)
                if np.all(np.isfinite(density)):
                    values = kernel.expectations(density)
                    errors = {
                        name: relative_error(values[name], reference[name])
                        for name in reference
                    }
                else:
                    errors = {name: float("inf") for name in reference}
                phase_rows.append(
                    {
                        "phase_fraction": float(phase),
                        **errors,
                        "maximum": max(errors.values()),
                    }
                )
            maximum_errors = np.asarray(
                [row["maximum"] for row in phase_rows], dtype=float
            )
            worst = phase_rows[int(np.argmax(maximum_errors))]
            rows.append(
                {
                    "case_id": case.case_id,
                    "model": case.model,
                    "regime": case.regime,
                    "intervals": intervals,
                    "grid_spacing_years": spacing,
                    "phase_sample_count": len(phase_rows),
                    "worst_phase_fraction": worst["phase_fraction"],
                    "maximum_constant_relative_error": max(
                        row["constant"] for row in phase_rows
                    ),
                    "maximum_affine_relative_error": max(
                        row["affine"] for row in phase_rows
                    ),
                    "maximum_cfc11_relative_error": max(
                        row["cfc11"] for row in phase_rows
                    ),
                    "maximum_relative_error": float(np.max(maximum_errors)),
                    "median_phase_maximum_relative_error": float(
                        np.median(maximum_errors)
                    ),
                    "central_90_width_years": widths[case.case_id],
                    "grid_points_per_central_90_width": (
                        widths[case.case_id] / spacing
                    ),
                }
            )
    return pd.DataFrame(rows)


def build_resolution_requirements(
    convergence: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Extract first tested fixed-grid resolution meeting each target."""
    rows: list[dict[str, Any]] = []
    for keys, group in convergence.groupby(["case_id", "model", "regime"], sort=False):
        case_id, model, regime = cast(tuple[str, str, str], keys)
        ordered = group.sort_values("intervals")
        for target in config.target_relative_errors:
            passing = ordered.loc[ordered["maximum_relative_error"] <= target]
            if passing.empty:
                selected = ordered.iloc[-1]
                status = "not_reached"
                required = np.nan
                lower_bound = int(selected["intervals"])
            else:
                selected = passing.iloc[0]
                status = "tested"
                required = int(selected["intervals"])
                lower_bound = int(selected["intervals"])
            previous = ordered.loc[ordered["intervals"] < lower_bound]
            rows.append(
                {
                    "case_id": case_id,
                    "model": model,
                    "regime": regime,
                    "target_relative_error": target,
                    "status": status,
                    "required_intervals": required,
                    "tested_interval_lower_bound": lower_bound,
                    "required_grid_spacing_years": (
                        float(selected["grid_spacing_years"])
                        if status == "tested"
                        else np.nan
                    ),
                    "maximum_relative_error_at_selected_grid": float(
                        selected["maximum_relative_error"]
                    ),
                    "previous_tested_intervals": (
                        int(previous.iloc[-1]["intervals"])
                        if not previous.empty
                        else np.nan
                    ),
                    "previous_tested_error": (
                        float(previous.iloc[-1]["maximum_relative_error"])
                        if not previous.empty
                        else np.nan
                    ),
                    "grid_points_per_central_90_width": float(
                        selected["grid_points_per_central_90_width"]
                    ),
                }
            )
    return pd.DataFrame(rows)


def _proposal_vectors(
    case: CaseSpec,
    model: Any,
    spacing: float,
    count: int,
) -> np.ndarray:
    # Irrational-looking offsets avoid manufacturing an exact coincidence
    # between a sampled midpoint and an integrable PDF singularity. Such a
    # coincidence remains part of the worst-phase convergence audit, but it
    # cannot define a finite repeated-cost timing.
    phases = np.mod(
        0.371 + np.arange(count, dtype=float) * 0.6180339887498949,
        1.0,
    )
    return np.vstack(
        [
            parameter_vector(model, phased_parameters(case, spacing, float(phase)))
            for phase in phases
        ]
    )


def _measure(
    operation: Callable[[], float],
    *,
    repeat: int,
    minimum_seconds: float,
    maximum_batches: int,
) -> tuple[float, int, float]:
    """Return median seconds per operation, batches, and a finite checksum."""
    started = time.perf_counter()
    warm_checksum = operation()
    warm_elapsed = time.perf_counter() - started
    if not np.isfinite(warm_checksum):
        raise RuntimeError("timing warm-up returned a non-finite checksum")
    batches = 1
    if warm_elapsed > 0.0 and warm_elapsed < minimum_seconds:
        batches = min(
            maximum_batches,
            max(1, int(math.ceil(minimum_seconds / warm_elapsed))),
        )
    elapsed_values = []
    checksum = 0.0
    for _ in range(repeat):
        started = time.perf_counter()
        current = 0.0
        for _batch in range(batches):
            current += operation()
        elapsed_values.append((time.perf_counter() - started) / batches)
        checksum = current / batches
    return float(median(elapsed_values)), batches, checksum


def _production_total(
    convolution: Convolution,
    model: Any,
    proposals: np.ndarray,
) -> float:
    total = 0.0
    for vector in proposals:
        model.set_param_from_array(vector)
        total += convolution.convolve(model)
    return total


def _adaptive_total(
    model: Any,
    proposals: np.ndarray,
    response: PiecewiseLinearResponse,
    config: ExperimentConfig,
) -> float:
    total = 0.0
    for vector in proposals:
        model.set_param_from_array(vector)
        value, _, _ = adaptive_expectation(
            model,
            response,
            relative_tolerance=config.adaptive_relative_tolerance,
            absolute_tolerance=config.adaptive_absolute_tolerance,
            tail_probability=config.adaptive_tail_probability,
        )
        total += value
    return total


def _fixed_total(
    model: Any,
    proposals: np.ndarray,
    kernel: FixedMidpointKernel,
) -> float:
    total = 0.0
    for vector in proposals:
        model.set_param_from_array(vector)
        density = np.asarray(model.pdf(kernel.ages), dtype=float)
        total += float(np.dot(kernel.tracer_weights, density))
    return total


def run_repeated_costs(
    cases: tuple[CaseSpec, ...],
    response: PiecewiseLinearResponse,
    tracer: Any,
    requirements: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Time varying-parameter evaluation at each tested accuracy target."""
    convolution = Convolution(tracer, config.observation_date)
    convolution.prepare(_configured_model(cases[0]))
    kernel_cache: dict[int, tuple[FixedMidpointKernel, float]] = {}
    rows: list[dict[str, Any]] = []
    for index, case in enumerate(cases, start=1):
        print(f"Repeated-cost timing {index}/{len(cases)}: {case.case_id}", flush=True)
        model = _configured_model(case)
        selected_requirements = requirements.loc[
            requirements["case_id"] == case.case_id
        ].sort_values("target_relative_error", ascending=False)
        finest_spacing = response.upper_age / int(
            selected_requirements["tested_interval_lower_bound"].max()
        )
        proposals = _proposal_vectors(
            case,
            model,
            finest_spacing,
            config.timing_proposal_count,
        )
        production_elapsed, production_batches, production_checksum = _measure(
            lambda current_model=model, current_proposals=proposals: _production_total(
                convolution, current_model, current_proposals
            ),
            repeat=config.timing_repeat,
            minimum_seconds=config.timing_minimum_seconds,
            maximum_batches=config.timing_maximum_batches,
        )
        adaptive_elapsed, adaptive_batches, adaptive_checksum = _measure(
            lambda current_model=model, current_proposals=proposals: _adaptive_total(
                current_model, current_proposals, response, config
            ),
            repeat=config.timing_repeat,
            minimum_seconds=config.timing_minimum_seconds,
            maximum_batches=config.timing_maximum_batches,
        )
        count = len(proposals)
        production_per_evaluation = production_elapsed / count
        adaptive_per_evaluation = adaptive_elapsed / count
        for requirement in selected_requirements.itertuples(index=False):
            intervals = int(requirement.tested_interval_lower_bound)
            if intervals not in kernel_cache:
                started = time.perf_counter()
                kernel_cache[intervals] = (
                    prepare_midpoint_kernel(response, intervals),
                    time.perf_counter() - started,
                )
            kernel, preparation_seconds = kernel_cache[intervals]
            fixed_elapsed, fixed_batches, fixed_checksum = _measure(
                lambda current_model=model, current_proposals=proposals, current_kernel=kernel: (
                    _fixed_total(current_model, current_proposals, current_kernel)
                ),
                repeat=config.timing_repeat,
                minimum_seconds=config.timing_minimum_seconds,
                maximum_batches=config.timing_maximum_batches,
            )
            fixed_per_evaluation = fixed_elapsed / count
            rows.append(
                {
                    "case_id": case.case_id,
                    "model": case.model,
                    "regime": case.regime,
                    "target_relative_error": requirement.target_relative_error,
                    "resolution_status": requirement.status,
                    "timed_fixed_intervals": intervals,
                    "maximum_relative_error_at_selected_grid": (
                        requirement.maximum_relative_error_at_selected_grid
                    ),
                    "fixed_grid_preparation_seconds": preparation_seconds,
                    "proposal_count": count,
                    "timing_repeat": config.timing_repeat,
                    "pyages_timing_batches": production_batches,
                    "adaptive_timing_batches": adaptive_batches,
                    "fixed_grid_timing_batches": fixed_batches,
                    "pyages_seconds_per_evaluation": production_per_evaluation,
                    "adaptive_seconds_per_evaluation": adaptive_per_evaluation,
                    "fixed_grid_seconds_per_evaluation": fixed_per_evaluation,
                    "adaptive_to_pyages_time_ratio": (
                        adaptive_per_evaluation / production_per_evaluation
                    ),
                    "fixed_grid_to_pyages_time_ratio": (
                        fixed_per_evaluation / production_per_evaluation
                    ),
                    "pyages_checksum": production_checksum,
                    "adaptive_checksum": adaptive_checksum,
                    "fixed_grid_checksum": fixed_checksum,
                }
            )
    return pd.DataFrame(rows)


def classify_gains(
    timings: pd.DataFrame,
    case_table: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Attach physical descriptors and explicit gain categories."""
    descriptors = case_table.loc[
        :,
        [
            "case_id",
            "category",
            "mean_years",
            "std_years",
            "central_90_width_years",
            "window_to_central_90_width_ratio",
            "mass_in_tracer_window",
        ],
    ]
    result = timings.merge(descriptors, on="case_id", validate="many_to_one")

    def label(row: pd.Series) -> str:
        ratio = float(row["fixed_grid_to_pyages_time_ratio"])
        unresolved = row["resolution_status"] != "tested"
        if ratio >= config.very_large_gain_ratio:
            base = "very_large"
        elif ratio >= config.large_gain_ratio:
            base = "large"
        elif ratio >= 2.0:
            base = "moderate"
        else:
            base = "limited"
        return f"at_least_{base}" if unresolved else base

    result["fixed_grid_gain_class"] = result.apply(label, axis=1)
    result["fixed_grid_gain_at_least_10x"] = (
        result["fixed_grid_to_pyages_time_ratio"] >= config.large_gain_ratio
    )
    result["fixed_grid_gain_at_least_100x"] = (
        result["fixed_grid_to_pyages_time_ratio"] >= config.very_large_gain_ratio
    )
    result["adaptive_gain_at_least_2x"] = (
        result["adaptive_to_pyages_time_ratio"] >= config.adaptive_significant_ratio
    )
    matched = result["resolution_status"] == "tested"
    result["matched_fixed_grid_gain_at_least_10x"] = (
        matched & result["fixed_grid_gain_at_least_10x"]
    )
    result["matched_fixed_grid_gain_at_least_100x"] = (
        matched & result["fixed_grid_gain_at_least_100x"]
    )
    result["unresolved_lower_bound_at_least_10x"] = (
        ~matched & result["fixed_grid_gain_at_least_10x"]
    )
    result["unresolved_lower_bound_at_least_100x"] = (
        ~matched & result["fixed_grid_gain_at_least_100x"]
    )
    return result
