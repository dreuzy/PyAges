# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# Pyright's pandas stubs cannot express the heterogeneous chain tables.
# pyright: reportArgumentType=false, reportAttributeAccessIssue=false, reportCallIssue=false

"""Reconstruct reader-facing 1D profiles and conditional 3D objective slices."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import combinations
from pathlib import Path
from typing import Any, Mapping, Sequence, cast

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LogNorm

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.article.usgs import objective, runtime  # noqa: E402
from scripts.article.usgs.build_case_catalog import (  # noqa: E402
    _SHOWCASE_1D_CASES,
    _SHOWCASE_3D_CASES,
    _build_mcmc_sources,
)


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return value


def _read_catalog(path: Path) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            record = json.loads(line)
            if not isinstance(record, dict):
                raise TypeError(f"Expected JSON objects in {path}")
            records[str(record["candidate_key"])] = record
    return records


def _effective_case_path(source: Path, key: str) -> Path:
    overlay = source / "inputs" / "uz_overlay" / "cases" / key / "case.json"
    if overlay.is_file():
        return overlay
    case_path = source / "inputs" / "cases" / key / "case.json"
    if not case_path.is_file():
        raise FileNotFoundError(case_path)
    return case_path


def _load_draws(paths: Sequence[str], names: Sequence[str]) -> pd.DataFrame:
    wanted = set(names) | {"relative_l1_percent"}
    frames: list[pd.DataFrame] = []
    for raw_path in paths:
        path = Path(raw_path)
        if not path.is_file():
            continue
        frame = pd.read_csv(path, usecols=lambda column: column in wanted)
        if set(names).issubset(frame.columns):
            frames.append(frame)
    if not frames:
        raise FileNotFoundError("No final chain files were available")
    draws = pd.concat(frames, ignore_index=True, sort=False)
    return (
        draws.loc[:, list(names) + ["relative_l1_percent"]]
        .apply(pd.to_numeric, errors="coerce")
        .replace([np.inf, -np.inf], np.nan)
        .dropna(subset=list(names))
    )


def _parameter_points(record: Mapping[str, Any]) -> dict[str, dict[str, float]]:
    parameters = cast(Sequence[Mapping[str, Any]], record["parameters"])
    contracts = {
        "Published": "published",
        "Direct L1": "l1_optimum",
        "Direct chi-square": "chi_square_optimum",
        "Best final draw": "best_mcmc",
    }
    points: dict[str, dict[str, float]] = {}
    for label, field in contracts.items():
        point = {
            str(parameter["name"]): float(parameter[field])
            for parameter in parameters
            if parameter.get(field) is not None
        }
        if len(point) == len(parameters):
            points[label] = point
    median = {
        str(parameter["name"]): float(parameter["posterior"]["median"])
        for parameter in parameters
        if parameter.get("posterior")
        and parameter["posterior"].get("median") is not None
    }
    if len(median) == len(parameters):
        points["Posterior median"] = median
    return points


def _marker_style(label: str) -> tuple[str, str, float]:
    return {
        "Published": ("o", "white", 48.0),
        "Direct L1": ("X", "darkorange", 95.0),
        "Direct chi-square": ("P", "lime", 85.0),
        "Best final draw": ("*", "red", 110.0),
        "Posterior median": ("D", "cyan", 58.0),
    }[label]


def _display_name(name: str) -> str:
    aliases = {
        "mean_age": "mean age",
        "model_parameter_1": "model parameter 1",
        "model_parameter_2_delta": "model parameter 2 delta",
        "fraction_component_1": "mixture fraction",
        "c1__mean_age": "component 1 mean age",
        "c2__mean_age": "component 2 mean age",
        "c1__model_parameter_1": "component 1 shape",
        "c2__model_parameter_1": "component 2 shape",
    }
    return aliases.get(name, name.replace("__", ": ").replace("_", " "))


def _score(problem: Any, parameters: Mapping[str, float]) -> float:
    return float(objective.score_parameters(problem, parameters)["relative_l1_percent"])


def _finite_log_limits(arrays: Sequence[np.ndarray]) -> tuple[float, float]:
    finite = np.concatenate([array[np.isfinite(array)] for array in arrays])
    if not len(finite):
        raise ValueError("The objective evaluation contains no finite value")
    positive = finite[finite > 0.0]
    lower = max(float(np.min(positive)) if len(positive) else 1.0e-8, 1.0e-8)
    upper = max(lower * 1.01, float(np.percentile(finite, 99.0)))
    return lower, upper


def _draw_markers_1d(
    axis: Any,
    problem: Any,
    name: str,
    points: Mapping[str, Mapping[str, float]],
) -> None:
    for label, point in points.items():
        marker, color, size = _marker_style(label)
        value = float(point[name])
        axis.scatter(
            [value],
            [_score(problem, point)],
            marker=marker,
            s=size,
            c=color,
            edgecolors="black",
            linewidths=0.8,
            label=label,
            zorder=6,
        )


def _profile_zoom(
    parameter: Mapping[str, Any],
    points: Mapping[str, Mapping[str, float]],
    draws: pd.DataFrame,
) -> tuple[float, float]:
    name = str(parameter["name"])
    lower, upper = float(parameter["lower"]), float(parameter["upper"])
    coordinates = [float(point[name]) for point in points.values()]
    posterior = parameter.get("posterior")
    if posterior:
        coordinates.extend(
            [float(posterior["lower_12_5"]), float(posterior["upper_87_5"])]
        )
    coordinates.extend(float(value) for value in draws[name].quantile((0.01, 0.99)))
    low, high = min(coordinates), max(coordinates)
    domain_width = upper - lower
    span = max(high - low, 0.04 * domain_width)
    padding = max(0.15 * span, 0.01 * domain_width)
    return max(lower, low - padding), min(upper, high + padding)


def _draw_profile(
    destination: Path,
    key: str,
    record: Mapping[str, Any],
    problem: Any,
    values_x: np.ndarray,
    values_y: np.ndarray,
    points: Mapping[str, Mapping[str, float]],
    draws: pd.DataFrame,
) -> None:
    parameter = cast(Sequence[Mapping[str, Any]], record["parameters"])[0]
    name = str(parameter["name"])
    zoom = _profile_zoom(parameter, points, draws)
    figure, axes = plt.subplots(1, 2, figsize=(15.5, 5.7), constrained_layout=True)
    for axis in axes:
        axis.plot(values_x, values_y, color="#234f7d", linewidth=2.0, zorder=3)
        axis.set_yscale("symlog", linthresh=1.0e-4)
        axis.set_xlabel(_display_name(name))
        axis.set_ylabel("Relative L1 objective (%)")
        axis.grid(alpha=0.2)
        _draw_markers_1d(axis, problem, name, points)
    axes[0].set_title("Full registered range")
    axes[1].set_xlim(*zoom)
    axes[1].set_title("Solution region and final retained draws")
    histogram = axes[1].twinx()
    histogram.hist(
        draws[name],
        bins=60,
        range=zoom,
        density=True,
        color="#d7a928",
        alpha=0.24,
        edgecolor="none",
        label="Final-draw density",
    )
    histogram.set_ylabel("Final-draw density")
    histogram.set_ylim(bottom=0.0)
    rug = draws[name].iloc[:: max(1, len(draws) // 1200)]
    axes[1].plot(
        rug,
        np.full(len(rug), 0.015),
        "|",
        color="black",
        alpha=0.13,
        markersize=5,
        transform=axes[1].get_xaxis_transform(),
        zorder=2,
    )
    handles, labels = axes[0].get_legend_handles_labels()
    density_handles, density_labels = histogram.get_legend_handles_labels()
    axes[0].legend(
        handles + density_handles,
        labels + density_labels,
        loc="best",
        fontsize=8,
    )
    identity = record["identity"]
    figure.suptitle(
        f"{key} — {identity['lpm_name']} — {identity['tracers']}\n"
        f"501-point objective profile; final stage: {record['mcmc']['stage']}"
    )
    temporary = destination.with_name(destination.stem + ".tmp.png")
    figure.savefig(temporary, dpi=180)
    plt.close(figure)
    temporary.replace(destination)


def _slice_values(
    problem: Any,
    names: Sequence[str],
    pair: tuple[int, int],
    fixed: Mapping[str, float],
    x_values: np.ndarray,
    y_values: np.ndarray,
) -> tuple[np.ndarray, dict[str, int]]:
    values = np.full((len(y_values), len(x_values)), np.nan, dtype=float)
    errors: dict[str, int] = {}
    for row_index, y_value in enumerate(y_values):
        for column_index, x_value in enumerate(x_values):
            parameters = dict(fixed)
            parameters[names[pair[0]]] = float(x_value)
            parameters[names[pair[1]]] = float(y_value)
            try:
                value = _score(problem, parameters)
                if math.isfinite(value):
                    values[row_index, column_index] = value
                else:
                    errors["non_finite"] = errors.get("non_finite", 0) + 1
            except Exception as error:  # every invalid node remains countable
                error_name = type(error).__name__
                errors[error_name] = errors.get(error_name, 0) + 1
    return values, errors


def _low_objective_limits(
    x_values: np.ndarray,
    y_values: np.ndarray,
    values: np.ndarray,
) -> tuple[tuple[float, float], tuple[float, float], float]:
    finite = values[np.isfinite(values)]
    threshold = float(np.percentile(finite, 5.0))
    rows, columns = np.where(np.isfinite(values) & (values <= threshold))
    if not len(rows):
        return (
            (float(x_values[0]), float(x_values[-1])),
            (float(y_values[0]), float(y_values[-1])),
            threshold,
        )
    padding = 3
    left = max(0, int(columns.min()) - padding)
    right = min(len(x_values) - 1, int(columns.max()) + padding)
    bottom = max(0, int(rows.min()) - padding)
    top = min(len(y_values) - 1, int(rows.max()) + padding)
    return (
        (float(x_values[left]), float(x_values[right])),
        (float(y_values[bottom]), float(y_values[top])),
        threshold,
    )


def _near_slice_draws(
    draws: pd.DataFrame,
    held_name: str,
    held_value: float,
) -> pd.DataFrame:
    distance = (draws[held_name] - held_value).abs()
    count = max(1, math.ceil(0.1 * len(draws)))
    selected = draws.loc[distance.nsmallest(count).index]
    if len(selected) > 2500:
        selected = selected.iloc[:: math.ceil(len(selected) / 2500)]
    return selected


def _draw_markers_2d(
    axis: Any,
    x_name: str,
    y_name: str,
    points: Mapping[str, Mapping[str, float]],
    *,
    legend: bool,
) -> None:
    for label, point in points.items():
        marker, color, size = _marker_style(label)
        axis.scatter(
            [point[x_name]],
            [point[y_name]],
            marker=marker,
            s=size,
            c=color,
            edgecolors="black",
            linewidths=0.8,
            label=label if legend else None,
            zorder=6,
        )


def _draw_slices(
    destination: Path,
    key: str,
    record: Mapping[str, Any],
    names: Sequence[str],
    pairs: Sequence[tuple[int, int]],
    grids: Sequence[tuple[np.ndarray, np.ndarray, np.ndarray]],
    fixed: Mapping[str, float],
    points: Mapping[str, Mapping[str, float]],
    draws: pd.DataFrame,
) -> None:
    lower, upper = _finite_log_limits([grid[2] for grid in grids])
    norm = LogNorm(vmin=lower, vmax=upper)
    figure, axes = plt.subplots(
        2, 3, figsize=(20.0, 11.5), constrained_layout=True, squeeze=False
    )
    surface = None
    for column, (pair, grid) in enumerate(zip(pairs, grids, strict=True)):
        x_values, y_values, values = grid
        x_name, y_name = names[pair[0]], names[pair[1]]
        held_index = next(index for index in range(3) if index not in pair)
        held_name = names[held_index]
        slice_draws = _near_slice_draws(draws, held_name, fixed[held_name])
        zoom_x, zoom_y, threshold = _low_objective_limits(x_values, y_values, values)
        display = np.where(np.isfinite(values), np.maximum(values, lower), np.nan)
        for row in (0, 1):
            axis = axes[row, column]
            surface = axis.pcolormesh(
                x_values,
                y_values,
                display,
                shading="auto",
                cmap="viridis_r",
                norm=norm,
            )
            axis.scatter(
                slice_draws[x_name],
                slice_draws[y_name],
                marker=".",
                s=7,
                c="white",
                edgecolors="none",
                alpha=0.25,
                rasterized=True,
                zorder=4,
            )
            _draw_markers_2d(
                axis, x_name, y_name, points, legend=row == 0 and column == 0
            )
            axis.set_xlabel(_display_name(x_name))
            axis.set_ylabel(_display_name(y_name))
            axis.grid(alpha=0.13)
        axes[0, column].set_title(
            f"{_display_name(x_name)} × {_display_name(y_name)}\n"
            f"fixed: {_display_name(held_name)} = {fixed[held_name]:.6g}",
            fontsize=10,
        )
        axes[1, column].set_xlim(*zoom_x)
        axes[1, column].set_ylim(*zoom_y)
        axes[1, column].set_title(
            f"Lowest 5% on this cut (J <= {threshold:.4g}%)", fontsize=10
        )
    if surface is not None:
        figure.colorbar(
            surface,
            ax=axes,
            label="Relative L1 objective (%) — common logarithmic scale",
            shrink=0.78,
        )
    axes[0, 0].legend(loc="best", fontsize=8)
    identity = record["identity"]
    figure.suptitle(
        f"{key} — {identity['lpm_name']} — {identity['tracers']}\n"
        "Pairwise conditional cuts through the direct L1 optimum; white points are "
        "the nearest 10% of final draws"
    )
    temporary = destination.with_name(destination.stem + ".tmp.png")
    figure.savefig(temporary, dpi=180)
    plt.close(figure)
    temporary.replace(destination)


def _surface_window(
    x_values: np.ndarray,
    y_values: np.ndarray,
    values: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Crop a conditional grid to its low-objective region."""
    x_limits, y_limits, _ = _low_objective_limits(x_values, y_values, values)
    x_mask = (x_values >= x_limits[0]) & (x_values <= x_limits[1])
    y_mask = (y_values >= y_limits[0]) & (y_values <= y_limits[1])
    return x_values[x_mask], y_values[y_mask], values[np.ix_(y_mask, x_mask)]


_INTERACTIVE_MAX_DRAWS = 4000
_INTERACTIVE_MAX_SURFACE_AXIS = 41
_INTERACTIVE_MARKER_COLORS = {
    "Published": "#f7f7f7",
    "Direct L1": "#ff8c00",
    "Direct chi-square": "#32cd32",
    "Best final draw": "#d62728",
    "Posterior median": "#17becf",
}


def _sample_indices(length: int, maximum: int) -> np.ndarray:
    """Return deterministic, endpoint-preserving indices for browser rendering."""
    if length <= maximum:
        return np.arange(length, dtype=int)
    return np.unique(np.rint(np.linspace(0, length - 1, maximum)).astype(int))


def _json_float(value: float) -> float:
    """Keep interactive payloads compact without hiding scientific precision."""
    return float(f"{value:.9g}")


def _json_grid(values: np.ndarray) -> list[list[float | None]]:
    return [
        [_json_float(float(value)) if np.isfinite(value) else None for value in row]
        for row in values
    ]


def _interactive_3d_payload(
    key: str,
    record: Mapping[str, Any],
    names: Sequence[str],
    pairs: Sequence[tuple[int, int]],
    grids: Sequence[tuple[np.ndarray, np.ndarray, np.ndarray]],
    fixed: Mapping[str, float],
    points: Mapping[str, Mapping[str, float]],
    draws: pd.DataFrame,
) -> dict[str, Any]:
    """Build a compact, deterministic payload for the high-DPI browser viewer."""
    cropped = [_surface_window(*grid) for grid in grids]
    finite_draws = draws.replace([np.inf, -np.inf], np.nan).dropna(
        subset=[*names, "relative_l1_percent"]
    )
    draw_indices = _sample_indices(len(finite_draws), _INTERACTIVE_MAX_DRAWS)
    finite_draws = finite_draws.iloc[draw_indices]
    draw_objective = finite_draws["relative_l1_percent"].to_numpy(dtype=float)
    lower, upper = _finite_log_limits(
        [surface[2] for surface in cropped] + [draw_objective]
    )
    log_lower, log_upper = math.log10(lower), math.log10(upper)
    objective = np.log10(np.clip(draw_objective, lower, upper))
    cloud_points = np.column_stack(
        [finite_draws[name].to_numpy(dtype=float) for name in names] + [objective]
    )
    marker_rows = [
        {
            "label": label,
            "color": _INTERACTIVE_MARKER_COLORS[label],
            "point": [_json_float(float(point[name])) for name in names],
        }
        for label, point in points.items()
    ]
    scenes: list[dict[str, Any]] = [
        {
            "kind": "points",
            "label": "Posterior draws",
            "axes": [_display_name(name) for name in names],
            "points": [
                [_json_float(float(value)) for value in row] for row in cloud_points
            ],
            "markers": marker_rows,
            "note": (
                f"{len(finite_draws):,} retained draws shown; color represents "
                "log10(relative L1 %)."
            ),
        }
    ]
    direct_objective = record["deterministic"].get("l1_at_l1_optimum_percent")
    direct_log = math.log10(min(max(float(direct_objective or lower), lower), upper))
    for pair_index, (pair, surface) in enumerate(
        zip(pairs, cropped, strict=True), start=1
    ):
        x_values, y_values, values = surface
        x_indices = _sample_indices(len(x_values), _INTERACTIVE_MAX_SURFACE_AXIS)
        y_indices = _sample_indices(len(y_values), _INTERACTIVE_MAX_SURFACE_AXIS)
        x_values = x_values[x_indices]
        y_values = y_values[y_indices]
        values = values[np.ix_(y_indices, x_indices)]
        valid = np.isfinite(values) & (values >= 0.0)
        display = np.full(values.shape, np.nan, dtype=float)
        display[valid] = np.log10(np.clip(values[valid], lower, upper))
        x_name, y_name = names[pair[0]], names[pair[1]]
        held_index = next(index for index in range(3) if index not in pair)
        held_name = names[held_index]
        scenes.append(
            {
                "kind": "surface",
                "label": f"Surface {pair_index}: {_display_name(x_name)} x {_display_name(y_name)}",
                "axes": [
                    _display_name(x_name),
                    _display_name(y_name),
                    "log10(relative L1 %)",
                ],
                "x": [_json_float(float(value)) for value in x_values],
                "y": [_json_float(float(value)) for value in y_values],
                "z": _json_grid(display),
                "markers": [
                    {
                        "label": "Direct L1",
                        "color": _INTERACTIVE_MARKER_COLORS["Direct L1"],
                        "point": [
                            _json_float(float(fixed[x_name])),
                            _json_float(float(fixed[y_name])),
                            _json_float(direct_log),
                        ],
                    }
                ],
                "note": (
                    f"Conditional cut with {_display_name(held_name)} fixed at "
                    f"{fixed[held_name]:.6g}."
                ),
            }
        )
    identity = record["identity"]
    return {
        "format_version": 1,
        "case_key": key,
        "title": f"{key} - {identity['lpm_name']} - {identity['tracers']}",
        "color": {
            "label": "log10(relative L1 %)",
            "minimum": _json_float(log_lower),
            "maximum": _json_float(log_upper),
        },
        "scenes": scenes,
    }


def _write_interactive_3d_payload(
    destination: Path,
    key: str,
    record: Mapping[str, Any],
    names: Sequence[str],
    pairs: Sequence[tuple[int, int]],
    grids: Sequence[tuple[np.ndarray, np.ndarray, np.ndarray]],
    fixed: Mapping[str, float],
    points: Mapping[str, Mapping[str, float]],
    draws: pd.DataFrame,
) -> None:
    payload = _interactive_3d_payload(
        key, record, names, pairs, grids, fixed, points, draws
    )
    temporary = destination.with_suffix(".tmp.json")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    temporary.replace(destination)


def _draw_3d_views(
    destination: Path,
    key: str,
    record: Mapping[str, Any],
    problem: Any,
    names: Sequence[str],
    pairs: Sequence[tuple[int, int]],
    grids: Sequence[tuple[np.ndarray, np.ndarray, np.ndarray]],
    fixed: Mapping[str, float],
    points: Mapping[str, Mapping[str, float]],
    draws: pd.DataFrame,
) -> None:
    """Render posterior parameter space and three conditional 3D surfaces."""
    cropped = [_surface_window(*grid) for grid in grids]
    draw_objective = draws["relative_l1_percent"].to_numpy(dtype=float)
    lower, upper = _finite_log_limits(
        [surface[2] for surface in cropped] + [draw_objective]
    )
    norm = LogNorm(vmin=lower, vmax=upper)
    colormap = plt.get_cmap("viridis_r")
    figure = plt.figure(figsize=(20.0, 15.0), constrained_layout=True)
    axes = [figure.add_subplot(2, 2, index, projection="3d") for index in range(1, 5)]

    cloud_axis = axes[0]
    finite_draws = draws.replace([np.inf, -np.inf], np.nan).dropna(
        subset=[*names, "relative_l1_percent"]
    )
    if len(finite_draws) > 6000:
        finite_draws = finite_draws.iloc[:: math.ceil(len(finite_draws) / 6000)]
    cloud_axis.scatter(
        finite_draws[names[0]],
        finite_draws[names[1]],
        finite_draws[names[2]],
        c=np.clip(finite_draws["relative_l1_percent"], lower, upper),
        cmap=colormap,
        norm=norm,
        marker=".",
        s=7,
        alpha=0.32,
        linewidths=0.0,
        rasterized=True,
        depthshade=False,
    )
    for label, point in points.items():
        marker, color, size = _marker_style(label)
        cloud_axis.scatter(
            [point[names[0]]],
            [point[names[1]]],
            [point[names[2]]],
            marker=marker,
            s=size,
            c=color,
            edgecolors="black",
            linewidths=0.8,
            label=label,
            depthshade=False,
        )
    cloud_axis.set_xlabel(_display_name(names[0]), labelpad=9)
    cloud_axis.set_ylabel(_display_name(names[1]), labelpad=9)
    cloud_axis.set_zlabel(_display_name(names[2]), labelpad=9)
    cloud_axis.set_title(
        "Final retained draws in the three-parameter space\n"
        "color = relative L1 objective",
        fontsize=10,
    )
    cloud_axis.view_init(elev=24, azim=-55)
    cloud_axis.set_box_aspect((1.05, 1.0, 0.8))
    cloud_axis.legend(loc="upper left", fontsize=7)

    direct_objective = max(_score(problem, fixed), lower)
    log_lower, log_upper = math.log10(lower), math.log10(upper)
    for axis, pair, surface in zip(axes[1:], pairs, cropped, strict=True):
        x_values, y_values, values = surface
        x_name, y_name = names[pair[0]], names[pair[1]]
        held_index = next(index for index in range(3) if index not in pair)
        held_name = names[held_index]
        x_grid, y_grid = np.meshgrid(x_values, y_values)
        display = np.clip(np.maximum(values, lower), lower, upper)
        log_values = np.log10(display)
        axis.plot_surface(
            x_grid,
            y_grid,
            log_values,
            cmap=colormap,
            vmin=log_lower,
            vmax=log_upper,
            rstride=max(1, len(y_values) // 35),
            cstride=max(1, len(x_values) // 35),
            linewidth=0.15,
            edgecolor=(0.1, 0.1, 0.1, 0.18),
            antialiased=True,
            shade=False,
            alpha=0.96,
        )
        axis.scatter(
            [fixed[x_name]],
            [fixed[y_name]],
            [math.log10(direct_objective)],
            marker="X",
            s=105,
            c="darkorange",
            edgecolors="black",
            linewidths=0.9,
            label="Direct L1 optimum",
            depthshade=False,
        )
        axis.set_xlabel(_display_name(x_name), labelpad=9)
        axis.set_ylabel(_display_name(y_name), labelpad=9)
        axis.set_zlabel("log10 relative L1 (%)", labelpad=8)
        axis.set_zlim(log_lower, log_upper)
        axis.set_title(
            f"Conditional surface: {_display_name(x_name)} x "
            f"{_display_name(y_name)}\n"
            f"fixed: {_display_name(held_name)} = {fixed[held_name]:.6g}",
            fontsize=10,
        )
        axis.view_init(elev=28, azim=-55)
        axis.set_box_aspect((1.05, 1.0, 0.72))
        axis.legend(loc="upper left", fontsize=7)

    colorbar = figure.colorbar(
        ScalarMappable(norm=norm, cmap=colormap),
        ax=axes,
        label="Relative L1 objective (%) - common logarithmic color scale",
        shrink=0.72,
        pad=0.035,
    )
    colorbar.ax.tick_params(labelsize=8)
    identity = record["identity"]
    figure.suptitle(
        f"{key} - {identity['lpm_name']} - {identity['tracers']}\n"
        "Three-parameter posterior and conditional objective surfaces through the "
        "direct L1 optimum",
        fontsize=14,
    )
    temporary = destination.with_name(destination.stem + ".tmp.png")
    figure.savefig(temporary, dpi=180)
    plt.close(figure)
    temporary.replace(destination)


def reconstruct_case(task: Mapping[str, Any]) -> dict[str, Any]:  # noqa: C901
    started = time.perf_counter()
    source = Path(str(task["source"]))
    output = Path(str(task["output"]))
    record = cast(dict[str, Any], task["record"])
    key = str(record["candidate_key"])
    dimension = int(record["identity"]["n_free_parameters"])
    resolution = int(task["resolution"])
    if dimension not in (1, 3):
        raise ValueError(f"{key}: expected dimension 1 or 3, found {dimension}")
    parameters = cast(Sequence[Mapping[str, Any]], record["parameters"])
    names = [str(parameter["name"]) for parameter in parameters]
    ranges = {
        str(parameter["name"]): (
            float(parameter["lower"]),
            float(parameter["upper"]),
        )
        for parameter in parameters
    }
    case_output = output / key
    case_output.mkdir(parents=True, exist_ok=True)
    case = _read_json(_effective_case_path(source, key))
    problem = runtime.build_problem(source, case, case_output / "runtime")
    draws = _load_draws(cast(Sequence[str], task["chain_files"]), names)
    points = _parameter_points(record)
    errors: dict[str, int] = {}
    interactive_name: str | None = None
    if dimension == 1:
        profile_path = case_output / "objective_profile_1d.npz"
        if profile_path.is_file():
            with np.load(profile_path) as archive:
                x_values = np.array(archive["parameter_values"], copy=True)
                y_values = np.array(archive["objective_relative_l1_percent"], copy=True)
        else:
            x_values = np.linspace(*ranges[names[0]], resolution)
            y_values = np.full(len(x_values), np.nan, dtype=float)
            for index, value in enumerate(x_values):
                try:
                    y_values[index] = _score(problem, {names[0]: float(value)})
                except Exception as error:
                    error_name = type(error).__name__
                    errors[error_name] = errors.get(error_name, 0) + 1
            np.savez_compressed(
                profile_path,
                parameter_name=names[0],
                parameter_values=x_values,
                objective_relative_l1_percent=y_values,
            )
        figure_path = case_output / "objective_profile_1d.png"
        _draw_profile(
            figure_path, key, record, problem, x_values, y_values, points, draws
        )
        figure_names = [figure_path.name]
    else:
        fixed = {
            str(parameter["name"]): float(parameter["l1_optimum"])
            for parameter in parameters
        }
        pairs = list(combinations(range(3), 2))
        grids: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
        archive: dict[str, np.ndarray] = {}
        slice_path = case_output / "objective_slices_3d.npz"
        if slice_path.is_file():
            with np.load(slice_path) as stored:
                for pair_index in range(1, 4):
                    grids.append(
                        (
                            np.array(stored[f"pair_{pair_index}_x"], copy=True),
                            np.array(stored[f"pair_{pair_index}_y"], copy=True),
                            np.array(stored[f"pair_{pair_index}_objective"], copy=True),
                        )
                    )
        else:
            for pair_index, pair in enumerate(pairs, start=1):
                x_values = np.linspace(*ranges[names[pair[0]]], resolution)
                y_values = np.linspace(*ranges[names[pair[1]]], resolution)
                values, pair_errors = _slice_values(
                    problem, names, pair, fixed, x_values, y_values
                )
                for error_name, count in pair_errors.items():
                    errors[error_name] = errors.get(error_name, 0) + count
                grids.append((x_values, y_values, values))
                archive[f"pair_{pair_index}_x"] = x_values
                archive[f"pair_{pair_index}_y"] = y_values
                archive[f"pair_{pair_index}_objective"] = values
                archive[f"pair_{pair_index}_names"] = np.asarray(
                    [names[pair[0]], names[pair[1]]]
                )
            np.savez_compressed(slice_path, **archive)
        figure_path = case_output / "objective_slices_3d.png"
        _draw_slices(
            figure_path,
            key,
            record,
            names,
            pairs,
            grids,
            fixed,
            points,
            draws,
        )
        view_path = case_output / "objective_views_3d.png"
        _draw_3d_views(
            view_path,
            key,
            record,
            problem,
            names,
            pairs,
            grids,
            fixed,
            points,
            draws,
        )
        interactive_path = case_output / "objective_views_3d.json"
        _write_interactive_3d_payload(
            interactive_path,
            key,
            record,
            names,
            pairs,
            grids,
            fixed,
            points,
            draws,
        )
        interactive_name = interactive_path.name
        figure_names = [figure_path.name, view_path.name]
    metadata = {
        "format_version": 2,
        "candidate_key": key,
        "dimension": dimension,
        "resolution": resolution,
        "parameter_names": names,
        "registered_ranges": ranges,
        "fixed_at_direct_l1": (
            {name: points["Direct L1"][name] for name in names}
            if dimension == 3
            else None
        ),
        "final_stage": record["mcmc"]["stage"],
        "retained_draws": len(draws),
        "invalid_nodes": sum(errors.values()),
        "error_types": errors,
        "elapsed_seconds": time.perf_counter() - started,
        "figure": figure_names[0],
        "figures": figure_names,
        "interactive_data": interactive_name,
    }
    (case_output / "dimension_figure_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return metadata


def export_interactive_case(task: Mapping[str, Any]) -> dict[str, Any]:
    """Export only cached 3D browser data without rebuilding scientific grids."""
    started = time.perf_counter()
    output = Path(str(task["output"]))
    record = cast(dict[str, Any], task["record"])
    key = str(record["candidate_key"])
    parameters = cast(Sequence[Mapping[str, Any]], record["parameters"])
    names = [str(parameter["name"]) for parameter in parameters]
    if len(names) != 3:
        raise ValueError(f"{key}: interactive export requires exactly 3 parameters")
    case_output = output / key
    slice_path = case_output / "objective_slices_3d.npz"
    if not slice_path.is_file():
        raise FileNotFoundError(
            f"{slice_path}: run the full 3D reconstruction before interactive export"
        )
    pairs = list(combinations(range(3), 2))
    grids: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
    with np.load(slice_path) as stored:
        for pair_index in range(1, 4):
            grids.append(
                (
                    np.array(stored[f"pair_{pair_index}_x"], copy=True),
                    np.array(stored[f"pair_{pair_index}_y"], copy=True),
                    np.array(stored[f"pair_{pair_index}_objective"], copy=True),
                )
            )
    draws = _load_draws(cast(Sequence[str], task["chain_files"]), names)
    fixed = {
        str(parameter["name"]): float(parameter["l1_optimum"])
        for parameter in parameters
    }
    destination = case_output / "objective_views_3d.json"
    _write_interactive_3d_payload(
        destination,
        key,
        record,
        names,
        pairs,
        grids,
        fixed,
        _parameter_points(record),
        draws,
    )
    return {
        "format_version": 1,
        "candidate_key": key,
        "dimension": 3,
        "retained_draws": len(draws),
        "interactive_data": destination.name,
        "elapsed_seconds": time.perf_counter() - started,
    }


def _arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reconstruct 1D profiles or conditional 3D objective slices."
    )
    parser.add_argument("--dimension", type=int, choices=(1, 3), required=True)
    parser.add_argument("--catalog-jsonl", type=Path, required=True)
    parser.add_argument("--mcmc-audit-csv", type=Path, required=True)
    parser.add_argument("--tempered-root", type=Path, required=True)
    parser.add_argument("--ess-root", type=Path, required=True)
    parser.add_argument("--priority-root", type=Path, required=True)
    parser.add_argument("--recovery-root", type=Path, action="append", default=[])
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--keys", nargs="+")
    parser.add_argument("--resolution", type=int)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument(
        "--interactive-only",
        action="store_true",
        help="export browser payloads from cached 3D grids without rebuilding figures",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    arguments = _arguments(argv)
    if arguments.interactive_only and arguments.dimension != 3:
        raise ValueError("--interactive-only is available only for 3D cases")
    records = _read_catalog(arguments.catalog_jsonl.resolve())
    showcases = _SHOWCASE_1D_CASES if arguments.dimension == 1 else _SHOWCASE_3D_CASES
    keys = arguments.keys or list(showcases)
    resolution = arguments.resolution or (501 if arguments.dimension == 1 else 81)
    audit = pd.read_csv(arguments.mcmc_audit_csv.resolve())
    sources, _ = _build_mcmc_sources(
        audit,
        arguments.tempered_root.resolve(),
        arguments.ess_root.resolve(),
        arguments.priority_root.resolve(),
        tuple(root.resolve() for root in arguments.recovery_root),
    )
    tasks: list[dict[str, Any]] = []
    for key in keys:
        if key not in records:
            raise KeyError(f"Missing catalogue record: {key}")
        record = records[key]
        actual_dimension = int(record["identity"]["n_free_parameters"])
        if actual_dimension != arguments.dimension:
            raise ValueError(
                f"{key}: requested {arguments.dimension}D but catalogue reports "
                f"{actual_dimension}D"
            )
        source = sources.get(key)
        if source is None or not source["chain_files"]:
            raise FileNotFoundError(f"Missing final chain registry for {key}")
        tasks.append(
            {
                "source": str(arguments.source.resolve()),
                "output": str(arguments.output.resolve()),
                "record": record,
                "resolution": resolution,
                "chain_files": [str(path) for path in source["chain_files"]],
            }
        )
    workers = min(max(1, arguments.workers), len(tasks))
    worker = export_interactive_case if arguments.interactive_only else reconstruct_case
    rows: list[dict[str, Any]] = []
    if workers == 1:
        for task in tasks:
            row = worker(task)
            rows.append(row)
            print(json.dumps(row, ensure_ascii=False, sort_keys=True), flush=True)
    else:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            futures = {executor.submit(worker, task): task for task in tasks}
            for future in as_completed(futures):
                row = future.result()
                rows.append(row)
                print(json.dumps(row, ensure_ascii=False, sort_keys=True), flush=True)
    rows.sort(key=lambda row: str(row["candidate_key"]))
    arguments.output.mkdir(parents=True, exist_ok=True)
    (arguments.output / "dimension_figure_summary.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
