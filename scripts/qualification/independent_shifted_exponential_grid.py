# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Standalone shifted-exponential quadrature and mesh illustration.

The script is intentionally independent from the :mod:`pyages` package. It
reproduces only the published CDF--partial-first-moment equation for one
synthetic affine tracer response. By default, it writes artifacts to the
retained reviewer-reserve evidence directory; ``--output`` can redirect them.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import sys
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import numpy.typing as npt
import scipy
from scipy.integrate import quad

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = (
    REPOSITORY_ROOT
    / "article"
    / "reports"
    / "reviewer_reserve"
    / "ad_hoc_shifted_exponential_grid"
    / "outputs"
)

UPPER_AGE = 80.0
TRACER_INTERCEPT = 0.25
TRACER_SLOPE = 0.0125
COARSE_STEP = 1.0
FINE_STEP = 0.05
SELECTED_SCALE = 0.35
QUAD_EPSABS = 1.0e-11
QUAD_EPSREL = 1.0e-11

FloatArray = npt.NDArray[np.float64]


def tracer_response(age: npt.ArrayLike) -> FloatArray:
    """Return the synthetic affine tracer response."""
    values = np.asarray(age, dtype=float)
    return TRACER_INTERCEPT + TRACER_SLOPE * values


def shifted_exponential_cdf_moment(
    age: npt.ArrayLike,
    shift: npt.ArrayLike,
    scale: npt.ArrayLike,
) -> tuple[FloatArray, FloatArray]:
    """Return shifted-exponential CDF and raw partial first moment."""
    ages, shifts, scales = np.broadcast_arrays(
        np.asarray(age, dtype=float),
        np.asarray(shift, dtype=float),
        np.asarray(scale, dtype=float),
    )
    if np.any(scales <= 0.0):
        raise ValueError("Every shifted-exponential scale must be positive")

    active = ages >= shifts
    reduced_age = np.where(active, (ages - shifts) / scales, 0.0)
    survival = np.exp(-reduced_age)
    cdf = np.where(active, -np.expm1(-reduced_age), 0.0)
    centered_moment = scales * (1.0 - survival * (1.0 + reduced_age))
    moment = np.where(active, shifts * cdf + centered_moment, 0.0)
    return np.asarray(cdf, dtype=float), np.asarray(moment, dtype=float)


def analytical_reference(shifts: FloatArray, scales: FloatArray) -> FloatArray:
    """Evaluate the finite-window affine convolution in closed form."""
    upper = np.full(np.broadcast(shifts, scales).shape, UPPER_AGE, dtype=float)
    lower = np.zeros_like(upper)
    upper_cdf, upper_moment = shifted_exponential_cdf_moment(upper, shifts, scales)
    lower_cdf, lower_moment = shifted_exponential_cdf_moment(lower, shifts, scales)
    mass = upper_cdf - lower_cdf
    moment = upper_moment - lower_moment
    return TRACER_INTERCEPT * mass + TRACER_SLOPE * moment


def cdf_partial_moment_batch(
    shifts: FloatArray,
    scales: FloatArray,
    step: float = COARSE_STEP,
) -> FloatArray:
    """Apply exact bin masses and moments on a tracer-response grid."""
    edges = np.arange(0.0, UPPER_AGE + 0.5 * step, step, dtype=float)
    if not math.isclose(float(edges[-1]), UPPER_AGE):
        edges = np.append(edges, UPPER_AGE)

    shifts_column = np.asarray(shifts, dtype=float).reshape(-1, 1)
    scales_column = np.asarray(scales, dtype=float).reshape(-1, 1)
    cdf, moment = shifted_exponential_cdf_moment(
        edges.reshape(1, -1), shifts_column, scales_column
    )
    weights = np.diff(cdf, axis=1)
    centered_moments = np.diff(moment, axis=1) - edges[:-1].reshape(1, -1) * weights
    left_values = tracer_response(edges[:-1]).reshape(1, -1)
    contributions = left_values * weights + TRACER_SLOPE * centered_moments
    return np.sum(contributions, axis=1)


def cdf_partial_moment_casewise_batch(
    shifts: FloatArray,
    scales: FloatArray,
    step: float = COARSE_STEP,
) -> FloatArray:
    """Apply the same CDF/moment calculation one case at a time.

    This case-wise variant is used only for timing so its dispatch structure
    matches the scalar adaptive-quadrature loop. Numerical output tables use
    the equivalent vectorized implementation above.
    """
    edges = np.arange(0.0, UPPER_AGE + 0.5 * step, step, dtype=float)
    if not math.isclose(float(edges[-1]), UPPER_AGE):
        edges = np.append(edges, UPPER_AGE)
    left_values = tracer_response(edges[:-1])

    values = np.empty_like(shifts, dtype=float)
    for index, (shift, scale) in enumerate(zip(shifts, scales, strict=True)):
        cdf, moment = shifted_exponential_cdf_moment(edges, shift, scale)
        weights = np.diff(cdf)
        centered_moments = np.diff(moment) - edges[:-1] * weights
        values[index] = np.sum(left_values * weights + TRACER_SLOPE * centered_moments)
    return values


def fixed_midpoint_batch(
    shifts: FloatArray,
    scales: FloatArray,
    step: float,
    *,
    chunk_size: int = 128,
) -> FloatArray:
    """Sample the LPM PDF on a fixed mesh using the midpoint rule."""
    edges = np.arange(0.0, UPPER_AGE + 0.5 * step, step, dtype=float)
    if not math.isclose(float(edges[-1]), UPPER_AGE):
        edges = np.append(edges, UPPER_AGE)
    midpoints = 0.5 * (edges[:-1] + edges[1:])
    widths = np.diff(edges)
    response = tracer_response(midpoints)

    flat_shifts = np.asarray(shifts, dtype=float).reshape(-1)
    flat_scales = np.asarray(scales, dtype=float).reshape(-1)
    values = np.empty_like(flat_shifts)
    for start in range(0, flat_shifts.size, chunk_size):
        stop = min(start + chunk_size, flat_shifts.size)
        local_shift = flat_shifts[start:stop, None]
        local_scale = flat_scales[start:stop, None]
        distance = midpoints[None, :] - local_shift
        density = np.where(
            distance >= 0.0,
            np.exp(-np.maximum(distance, 0.0) / local_scale) / local_scale,
            0.0,
        )
        values[start:stop] = np.sum(
            density * response[None, :] * widths[None, :], axis=1
        )
    return values


def adaptive_quad_one(shift: float, scale: float) -> tuple[float, int]:
    """Integrate one case adaptively from the known support boundary."""
    if shift >= UPPER_AGE:
        return 0.0, 0

    def integrand(age: float) -> float:
        density = math.exp(-(age - shift) / scale) / scale
        return (TRACER_INTERCEPT + TRACER_SLOPE * age) * density

    value, _error, information = quad(
        integrand,
        shift,
        UPPER_AGE,
        epsabs=QUAD_EPSABS,
        epsrel=QUAD_EPSREL,
        limit=200,
        full_output=1,
    )
    return float(value), int(information["neval"])


def adaptive_quad_batch(
    shifts: FloatArray,
    scales: FloatArray,
) -> tuple[FloatArray, npt.NDArray[np.int64]]:
    """Evaluate all cases with adaptive quadrature."""
    values = np.empty_like(shifts, dtype=float)
    evaluations = np.empty_like(shifts, dtype=np.int64)
    for index, (shift, scale) in enumerate(zip(shifts, scales, strict=True)):
        values[index], evaluations[index] = adaptive_quad_one(
            float(shift), float(scale)
        )
    return values, evaluations


def benchmark(
    function: Callable[[], Any],
    *,
    minimum_repetitions: int,
    maximum_repetitions: int,
    minimum_elapsed: float = 0.35,
) -> tuple[float, int]:
    """Return the median duration of repeated complete batches."""
    function()
    durations: list[float] = []
    while (
        len(durations) < minimum_repetitions or sum(durations) < minimum_elapsed
    ) and len(durations) < maximum_repetitions:
        start = time.perf_counter()
        function()
        durations.append(time.perf_counter() - start)
    return float(np.median(durations)), len(durations)


def error_metrics(values: FloatArray, reference: FloatArray) -> dict[str, float]:
    """Return compact absolute and relative error summaries."""
    error = np.asarray(values, dtype=float) - np.asarray(reference, dtype=float)
    relative = error / np.maximum(np.abs(reference), np.finfo(float).tiny)
    return {
        "max_abs_error": float(np.max(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(np.square(error)))),
        "max_abs_relative_error": float(np.max(np.abs(relative))),
    }


def regularity_metrics(values: FloatArray, reference: FloatArray) -> dict[str, float]:
    """Measure variation in the residual along a smooth shift scan."""
    residual = np.asarray(values, dtype=float) - np.asarray(reference, dtype=float)
    return {
        "residual_rmse": float(np.sqrt(np.mean(np.square(residual)))),
        "residual_total_variation": float(np.sum(np.abs(np.diff(residual)))),
        "max_residual_jump": float(np.max(np.abs(np.diff(residual)))),
    }


def write_csv(path: Path, columns: dict[str, npt.ArrayLike]) -> None:
    """Write equal-length numerical columns with stable precision."""
    names = list(columns)
    arrays = [np.asarray(columns[name]).reshape(-1) for name in names]
    lengths = {array.size for array in arrays}
    if len(lengths) != 1:
        raise ValueError(f"CSV columns have unequal lengths: {sorted(lengths)}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(names)
        for row in zip(*arrays, strict=True):
            writer.writerow(
                f"{float(value):.17g}"
                if np.issubdtype(type(value), np.floating)
                else str(int(value))
                for value in row
            )


def plot_figure(
    *,
    scan_shifts: FloatArray,
    scan_reference: FloatArray,
    scan_cdf: FloatArray,
    scan_quad: FloatArray,
    scan_coarse: FloatArray,
    scan_fine: FloatArray,
    method_metrics: dict[str, dict[str, float]],
    timings: dict[str, dict[str, float | int]],
    output: Path,
) -> None:
    """Create the four-panel scientific illustration."""
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "legend.fontsize": 8,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "figure.dpi": 150,
        }
    )
    colors = {
        "reference": "#202020",
        "cdf": "#1665a7",
        "quad": "#6a3d9a",
        "coarse": "#d95f02",
        "fine": "#1b9e77",
    }
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 7.6), constrained_layout=True)
    ax_a, ax_b, ax_c, ax_d = axes.flat

    # Panel A: the support shift moves relative to fixed midpoint nodes.
    local_age = np.linspace(16.0, 23.0, 1200)
    example_shifts = (18.12, 18.42)
    coarse_midpoints = np.arange(16.5, 23.0, COARSE_STEP)
    for position, line_style, marker in zip(
        example_shifts, ("-", "--"), ("o", "s"), strict=True
    ):
        distance = local_age - position
        density = np.where(
            distance >= 0.0,
            np.exp(-np.maximum(distance, 0.0) / SELECTED_SCALE) / SELECTED_SCALE,
            0.0,
        )
        sampled_distance = coarse_midpoints - position
        sampled_density = np.where(
            sampled_distance >= 0.0,
            np.exp(-np.maximum(sampled_distance, 0.0) / SELECTED_SCALE)
            / SELECTED_SCALE,
            0.0,
        )
        ax_a.plot(
            local_age,
            density,
            line_style,
            linewidth=1.6,
            label=f"shift = {position:.2f} yr",
        )
        ax_a.plot(
            coarse_midpoints,
            sampled_density,
            marker,
            linestyle="none",
            markersize=4.2,
        )
    ax_a.vlines(
        coarse_midpoints,
        0.0,
        0.10,
        color="#777777",
        linewidth=0.6,
        alpha=0.7,
    )
    ax_a.set(
        title="A  Moving density sampled on a coarse fixed mesh",
        xlabel="Water age (yr)",
        ylabel="Shifted-exponential density (yr$^{-1}$)",
        xlim=(16.0, 23.0),
    )
    ax_a.legend(frameon=False, loc="upper right")

    # Panel B: concentration regularity.
    ax_b.plot(
        scan_shifts,
        scan_coarse,
        color=colors["coarse"],
        linewidth=1.0,
        label=f"Fixed midpoint, h = {COARSE_STEP:g} yr",
    )
    ax_b.plot(
        scan_shifts,
        scan_fine,
        color=colors["fine"],
        linewidth=1.0,
        label=f"Fixed midpoint, h = {FINE_STEP:g} yr",
    )
    ax_b.plot(
        scan_shifts,
        scan_reference,
        color=colors["reference"],
        linewidth=2.0,
        label="Analytical reference",
    )
    ax_b.plot(
        scan_shifts,
        scan_cdf,
        color=colors["cdf"],
        linestyle="--",
        linewidth=1.1,
        label="CDF--partial moment",
    )
    ax_b.set(
        title=f"B  Predicted concentration as shift varies (scale = {SELECTED_SCALE:g} yr)",
        xlabel="Shift (yr)",
        ylabel="Predicted concentration (a.u.)",
    )
    ax_b.legend(frameon=False, ncol=2, loc="upper left")

    # Panel C: signed residual makes the mesh-periodic aliasing visible.
    ax_c.axhline(0.0, color="#555555", linewidth=0.7)
    ax_c.plot(
        scan_shifts,
        scan_coarse - scan_reference,
        color=colors["coarse"],
        linewidth=1.0,
        label=f"Fixed h = {COARSE_STEP:g} yr",
    )
    ax_c.plot(
        scan_shifts,
        scan_fine - scan_reference,
        color=colors["fine"],
        linewidth=1.0,
        label=f"Fixed h = {FINE_STEP:g} yr",
    )
    ax_c.plot(
        scan_shifts,
        scan_quad - scan_reference,
        color=colors["quad"],
        linewidth=0.9,
        label="Adaptive quadrature",
    )
    ax_c.plot(
        scan_shifts,
        scan_cdf - scan_reference,
        color=colors["cdf"],
        linestyle="--",
        linewidth=0.9,
        label="CDF--partial moment",
    )
    ax_c.set(
        title="C  Signed numerical error along the same scan",
        xlabel="Shift (yr)",
        ylabel="Calculated minus reference (a.u.)",
    )
    ax_c.legend(frameon=False, ncol=2, loc="upper left")

    # Panel D: method-level accuracy/time comparison across all cases.
    method_order = (
        ("cdf_partial_moment", "CDF--partial moment, case-wise", "cdf", "o"),
        (
            "cdf_partial_moment_vectorized",
            "CDF--partial moment, vectorized",
            "cdf",
            "P",
        ),
        ("adaptive_quad", "Adaptive quadrature", "quad", "D"),
        ("fixed_midpoint_coarse", "Fixed mesh, coarse", "coarse", "s"),
        ("fixed_midpoint_fine", "Fixed mesh, refined", "fine", "^"),
    )
    for key, label, color_key, marker in method_order:
        time_per_case = float(timings[key]["median_seconds_per_case"])
        rmse = max(method_metrics[key]["rmse"], 1.0e-18)
        ax_d.scatter(
            time_per_case,
            rmse,
            s=55,
            color=colors[color_key],
            marker=marker,
            label=label,
            zorder=3,
        )
    ax_d.axhline(
        1.0e-10,
        color="#777777",
        linestyle=":",
        linewidth=0.9,
        label="Accuracy target $10^{-10}$",
    )
    ax_d.set_xscale("log")
    ax_d.set_yscale("log")
    ax_d.grid(True, which="both", linewidth=0.4, alpha=0.25)
    ax_d.set(
        title="D  Error--time trade-off over position--width cases",
        xlabel="Median elapsed time per case (s)",
        ylabel="Concentration RMSE (a.u.)",
    )
    ax_d.legend(frameon=False, loc="best")

    figure_path = output / "shifted_exponential_mesh_effects"
    fig.savefig(figure_path.with_suffix(".png"), dpi=300)
    fig.savefig(figure_path.with_suffix(".pdf"))
    plt.close(fig)


def render_results_markdown(summary: dict[str, Any]) -> str:
    """Create a concise, manuscript-oriented interpretation."""
    timings = summary["timings"]
    errors = summary["errors"]
    regularity = summary["regularity_scan"]
    casewise_ratio = (
        timings["adaptive_quad"]["median_seconds_per_case"]
        / timings["cdf_partial_moment"]["median_seconds_per_case"]
    )
    vectorized_ratio = (
        timings["adaptive_quad"]["median_seconds_per_case"]
        / timings["cdf_partial_moment_vectorized"]["median_seconds_per_case"]
    )
    if casewise_ratio >= 1.0:
        casewise_statement = (
            "the case-wise CDF--partial-first-moment calculation is "
            f"{casewise_ratio:.1f} times faster than adaptive quadrature"
        )
    else:
        casewise_statement = (
            "adaptive quadrature is "
            f"{1.0 / casewise_ratio:.1f} times faster than the case-wise "
            "CDF--partial-first-moment calculation"
        )
    caption = (
        "**Ad hoc illustration of shifted-exponential integration and mesh "
        "aliasing.** (A) Two shifted-exponential densities with the same "
        f"scale ({SELECTED_SCALE:g} yr) but nearby shifts are sampled very "
        f"differently by a fixed {COARSE_STEP:g}-yr midpoint mesh. "
        "(B--C) As the shift varies continuously, the under-resolved fixed "
        "mesh produces a mesh-periodic oscillation in predicted "
        "concentration and signed error; refinement reduces but does not "
        "define the error a priori. The CDF--partial-first-moment formulation "
        "and adaptive quadrature remain superposed on the analytical "
        "reference at the plotted scale. (D) Accuracy and median calculation "
        "time are compared over the same position--width cases. The fixed "
        "coarse calculation is included only to expose under-resolution and "
        "is not the production PyAges algorithm."
    )
    return f"""# Results from the ad hoc shifted-exponential grid study

## Main numerical result

The benchmark contains {summary["case_count"]} combinations of shift and scale.
Both high-accuracy calculations satisfy the declared absolute-error target of
`1e-10`:

| Calculation | Maximum absolute error | RMSE | Median time per case |
| --- | ---: | ---: | ---: |
| CDF--partial first moment, case-wise | {errors["cdf_partial_moment"]["max_abs_error"]:.3e} | {errors["cdf_partial_moment"]["rmse"]:.3e} | {timings["cdf_partial_moment"]["median_seconds_per_case"]:.3e} s |
| CDF--partial first moment, vectorized batch | {errors["cdf_partial_moment_vectorized"]["max_abs_error"]:.3e} | {errors["cdf_partial_moment_vectorized"]["rmse"]:.3e} | {timings["cdf_partial_moment_vectorized"]["median_seconds_per_case"]:.3e} s |
| Adaptive quadrature | {errors["adaptive_quad"]["max_abs_error"]:.3e} | {errors["adaptive_quad"]["rmse"]:.3e} | {timings["adaptive_quad"]["median_seconds_per_case"]:.3e} s |
| Fixed midpoint, 1 yr | {errors["fixed_midpoint_coarse"]["max_abs_error"]:.3e} | {errors["fixed_midpoint_coarse"]["rmse"]:.3e} | {timings["fixed_midpoint_coarse"]["median_seconds_per_case"]:.3e} s |
| Fixed midpoint, 0.05 yr | {errors["fixed_midpoint_fine"]["max_abs_error"]:.3e} | {errors["fixed_midpoint_fine"]["rmse"]:.3e} | {timings["fixed_midpoint_fine"]["median_seconds_per_case"]:.3e} s |

On this synthetic affine-response problem, {casewise_statement}. In contrast,
vectorizing all independent CDF/moment cases gives a throughput ratio of
{vectorized_ratio:.1f} in its favor over the scalar adaptive-quadrature loop.
The difference shows why batching must not be presented as a gain intrinsic to
the integration formula. These ratios are specific to the machine, case array,
and standalone implementations used here; neither is a workflow speedup.

For the continuous shift scan at scale `{SELECTED_SCALE:g} yr`, the residual
total variation is `{regularity["fixed_midpoint_coarse"]["residual_total_variation"]:.3e}`
on the under-resolved one-year mesh, compared with
`{regularity["cdf_partial_moment"]["residual_total_variation"]:.3e}` for the
CDF--partial-first-moment formulation.

## Proposed caption

{caption}

## Interpretation boundary

The experiment isolates the numerical integration mechanism by using an affine
tracer response and a known analytical reference. It demonstrates a mechanism
for non-physical oscillation when a shifted, narrow density is sampled on a
mesh that does not follow its support. It does not measure end-to-end PyAges
runtime, realistic tracer-history preparation, calibration cost, or field-data
uncertainty.
"""


def main(argv: Sequence[str] | None = None) -> int:
    """Run the benchmark, verify it, and write the requested artifacts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="artifact directory (defaults to the reviewer-reserve evidence folder)",
    )
    args = parser.parse_args(argv)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    shift_axis = np.linspace(2.15, 59.85, 97)
    scale_axis = np.geomspace(0.08, 8.0, 31)
    scale_grid, shift_grid = np.meshgrid(scale_axis, shift_axis, indexing="ij")
    case_shifts = shift_grid.reshape(-1)
    case_scales = scale_grid.reshape(-1)
    case_count = case_shifts.size

    reference = analytical_reference(case_shifts, case_scales)
    cdf_values = cdf_partial_moment_batch(case_shifts, case_scales)
    quad_values, quad_evaluations = adaptive_quad_batch(case_shifts, case_scales)
    coarse_values = fixed_midpoint_batch(case_shifts, case_scales, COARSE_STEP)
    fine_values = fixed_midpoint_batch(case_shifts, case_scales, FINE_STEP)

    method_values = {
        "cdf_partial_moment": cdf_values,
        "cdf_partial_moment_vectorized": cdf_values,
        "adaptive_quad": quad_values,
        "fixed_midpoint_coarse": coarse_values,
        "fixed_midpoint_fine": fine_values,
    }
    errors = {
        name: error_metrics(values, reference) for name, values in method_values.items()
    }

    if errors["cdf_partial_moment"]["max_abs_error"] > 1.0e-12:
        raise RuntimeError("CDF--partial-moment result failed its exactness check")
    if errors["adaptive_quad"]["max_abs_error"] > 1.0e-10:
        raise RuntimeError("Adaptive quadrature missed the declared accuracy target")

    timings: dict[str, dict[str, float | int]] = {}
    timing_specs: tuple[tuple[str, Callable[[], Any], int, int], ...] = (
        (
            "cdf_partial_moment",
            lambda: cdf_partial_moment_casewise_batch(case_shifts, case_scales),
            3,
            10,
        ),
        (
            "cdf_partial_moment_vectorized",
            lambda: cdf_partial_moment_batch(case_shifts, case_scales),
            7,
            200,
        ),
        (
            "adaptive_quad",
            lambda: adaptive_quad_batch(case_shifts, case_scales),
            3,
            5,
        ),
        (
            "fixed_midpoint_coarse",
            lambda: fixed_midpoint_batch(case_shifts, case_scales, COARSE_STEP),
            7,
            200,
        ),
        (
            "fixed_midpoint_fine",
            lambda: fixed_midpoint_batch(case_shifts, case_scales, FINE_STEP),
            5,
            30,
        ),
    )
    for name, function, minimum_repetitions, maximum_repetitions in timing_specs:
        batch_seconds, repetitions = benchmark(
            function,
            minimum_repetitions=minimum_repetitions,
            maximum_repetitions=maximum_repetitions,
        )
        timings[name] = {
            "median_batch_seconds": batch_seconds,
            "median_seconds_per_case": batch_seconds / case_count,
            "repetitions": repetitions,
        }

    scan_shifts = np.linspace(10.01, 50.01, 1601)
    scan_scales = np.full_like(scan_shifts, SELECTED_SCALE)
    scan_reference = analytical_reference(scan_shifts, scan_scales)
    scan_cdf = cdf_partial_moment_batch(scan_shifts, scan_scales)
    scan_quad, scan_quad_evaluations = adaptive_quad_batch(scan_shifts, scan_scales)
    scan_coarse = fixed_midpoint_batch(scan_shifts, scan_scales, COARSE_STEP)
    scan_fine = fixed_midpoint_batch(scan_shifts, scan_scales, FINE_STEP)
    scan_values = {
        "cdf_partial_moment": scan_cdf,
        "adaptive_quad": scan_quad,
        "fixed_midpoint_coarse": scan_coarse,
        "fixed_midpoint_fine": scan_fine,
    }
    regularity = {
        name: regularity_metrics(values, scan_reference)
        for name, values in scan_values.items()
    }
    if not (
        regularity["fixed_midpoint_coarse"]["residual_total_variation"]
        > regularity["fixed_midpoint_fine"]["residual_total_variation"]
    ):
        raise RuntimeError("Mesh refinement did not reduce residual variation")

    summary: dict[str, Any] = {
        "study": "ad_hoc_shifted_exponential_grid",
        "case_count": int(case_count),
        "finite_window_years": [0.0, UPPER_AGE],
        "shift_range_years": [float(shift_axis[0]), float(shift_axis[-1])],
        "shift_count": int(shift_axis.size),
        "scale_range_years": [float(scale_axis[0]), float(scale_axis[-1])],
        "scale_count": int(scale_axis.size),
        "selected_oscillation_scale_years": SELECTED_SCALE,
        "tracer_response": {
            "formula": "K(age) = intercept + slope * age",
            "intercept": TRACER_INTERCEPT,
            "slope_per_year": TRACER_SLOPE,
        },
        "meshes": {
            "cdf_partial_moment_step_years": COARSE_STEP,
            "fixed_midpoint_coarse_step_years": COARSE_STEP,
            "fixed_midpoint_fine_step_years": FINE_STEP,
        },
        "adaptive_quadrature": {
            "epsabs": QUAD_EPSABS,
            "epsrel": QUAD_EPSREL,
            "median_function_evaluations": float(np.median(quad_evaluations)),
            "maximum_function_evaluations": int(np.max(quad_evaluations)),
        },
        "errors": errors,
        "timings": timings,
        "regularity_scan": regularity,
        "environment": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
            "platform": platform.platform(),
            "executable": sys.executable,
        },
        "scope_note": (
            "Standalone equation-level illustration; no pyages import and no "
            "end-to-end workflow timing."
        ),
    }

    write_csv(
        output / "benchmark_cases.csv",
        {
            "shift_years": case_shifts,
            "scale_years": case_scales,
            "reference": reference,
            "cdf_partial_moment": cdf_values,
            "adaptive_quad": quad_values,
            "adaptive_quad_neval": quad_evaluations,
            "fixed_midpoint_coarse": coarse_values,
            "fixed_midpoint_fine": fine_values,
        },
    )
    write_csv(
        output / "oscillation_scan.csv",
        {
            "shift_years": scan_shifts,
            "scale_years": scan_scales,
            "reference": scan_reference,
            "cdf_partial_moment": scan_cdf,
            "adaptive_quad": scan_quad,
            "adaptive_quad_neval": scan_quad_evaluations,
            "fixed_midpoint_coarse": scan_coarse,
            "fixed_midpoint_fine": scan_fine,
        },
    )
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output / "RESULTS.md").write_text(
        render_results_markdown(summary),
        encoding="utf-8",
    )
    plot_figure(
        scan_shifts=scan_shifts,
        scan_reference=scan_reference,
        scan_cdf=scan_cdf,
        scan_quad=scan_quad,
        scan_coarse=scan_coarse,
        scan_fine=scan_fine,
        method_metrics=errors,
        timings=timings,
        output=output,
    )

    print(f"Wrote isolated study artifacts to {output}")
    print(
        "Maximum absolute errors: "
        f"CDF/PFM={errors['cdf_partial_moment']['max_abs_error']:.3e}, "
        f"adaptive={errors['adaptive_quad']['max_abs_error']:.3e}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
