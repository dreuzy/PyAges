# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# Pyright's pandas stubs cannot express the dynamic index and itertuples schema
# used by this offline reconstruction report; retain all other diagnostics.
# pyright: reportArgumentType=false, reportAttributeAccessIssue=false

"""Reconstruct complete two-dimensional USGS objective surfaces."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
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
from matplotlib.colors import LogNorm, Normalize

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.article.usgs import objective, runtime  # noqa: E402
from scripts.article.usgs.common import sha256_file  # noqa: E402

PUBLISHED_LABEL = "Published"
BEST_TARGET_TEMPERATURE_DRAW_LABEL = "Best target-temperature draw"
TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL = "Target-temperature posterior median"
RELATIVE_L1_LOG_SCALE_LABEL = "Relative L1 objective J (%) — log scale"


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise TypeError(f"expected an object: {path}")
    return value


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temporary.write_text(text, encoding="utf-8")
    for attempt in range(50):
        try:
            temporary.replace(path)
            return
        except PermissionError:
            if attempt == 49:
                raise
            time.sleep(0.1)


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    _atomic_text(
        path,
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
    )


def _effective_case_path(source: Path, key: str) -> tuple[Path, str]:
    overlay = source / "inputs" / "uz_overlay" / "cases" / key / "case.json"
    if overlay.is_file():
        return overlay, "task_local_uz_overlay"
    path = source / "inputs" / "cases" / key / "case.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    return path, "frozen_source"


def _parameter_contract(
    campaign: Path, key: str
) -> tuple[list[str], dict[str, tuple[float, float]]]:
    marker = _read_json(
        campaign / "reference" / "runs" / key / "pilot" / "pilot_complete.json"
    )
    names = [str(name) for name in cast(Sequence[object], marker["free_parameters"])]
    if len(names) != 2:
        raise ValueError(f"{key}: expected two free parameters, got {len(names)}")
    raw_ranges = cast(Mapping[str, Sequence[float]], marker["parameter_ranges"])
    ranges = {
        name: (float(raw_ranges[name][0]), float(raw_ranges[name][1])) for name in names
    }
    return names, ranges


def _resolve_direct_audit(campaign: Path, requested: object) -> Path | None:
    if requested:
        path = Path(str(requested)).resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        return path
    protocol_path = campaign / "campaign_protocol.json"
    if not protocol_path.is_file():
        return None
    protocol = _read_json(protocol_path)
    source_audit = protocol.get("audit")
    if not source_audit:
        return None
    source_path = Path(str(source_audit))
    candidates = (
        source_path,
        source_path.parent / "analysis_directe_complete_900" / "priority_cases_900.csv",
    )
    for path in reversed(candidates):
        if path.is_file() and {
            "l1_parameters_json",
            "chi_parameters_json",
        }.issubset(pd.read_csv(path, nrows=0).columns):
            return path
    return None


def _direct_points(
    audit_path: Path | None,
    key: str,
    names: Sequence[str],
) -> dict[str, dict[str, float]]:
    if audit_path is None:
        return {}
    frame = pd.read_csv(audit_path)
    selected = frame.loc[frame["candidate_key"].astype(str).eq(key)]
    if selected.empty:
        return {}
    row = selected.iloc[0]
    points: dict[str, dict[str, float]] = {}
    contracts = (
        ("Direct L1", "l1_parameters_json", "l1_selected_optimizer"),
        ("Direct χ²", "chi_parameters_json", "chi_selected_optimizer"),
    )
    for prefix, parameters_column, optimizer_column in contracts:
        raw_parameters = row.get(parameters_column)
        if not isinstance(raw_parameters, str) or not raw_parameters.strip():
            continue
        parameters = json.loads(raw_parameters)
        if not isinstance(parameters, dict) or not all(
            name in parameters for name in names
        ):
            continue
        optimizer = str(row.get(optimizer_column) or "optimiseur").upper()
        points[f"{prefix} ({optimizer})"] = {
            name: float(parameters[name]) for name in names
        }
    return points


def _tempered_points(
    campaign: Path,
    key: str,
    names: Sequence[str],
    result: Mapping[str, Any],
) -> tuple[dict[str, dict[str, float]], pd.DataFrame]:
    published_value = result["published_parameters"]
    published = (
        json.loads(published_value)
        if isinstance(published_value, str)
        else published_value
    )
    paths = sorted(
        (campaign / "tempered" / "runs" / key).glob("ensemble_*/cold_chain.csv.gz")
    )
    if not paths:
        raise FileNotFoundError(f"no target-temperature chains for {key}")
    frames: list[pd.DataFrame] = []
    for path in paths:
        ensemble = int(path.parent.name.rsplit("_", 1)[-1])
        frame = pd.read_csv(path)
        selected = frame.loc[:, list(names) + ["relative_l1_percent"]].apply(
            pd.to_numeric, errors="coerce"
        )
        selected["ensemble"] = ensemble
        selected["draw"] = np.arange(len(selected), dtype=int)
        frames.append(selected)
    pooled = pd.concat(frames, ignore_index=True)
    best = pooled.loc[pooled["relative_l1_percent"].idxmin()]
    points = {
        PUBLISHED_LABEL: {name: float(published[name]) for name in names},
        BEST_TARGET_TEMPERATURE_DRAW_LABEL: {name: float(best[name]) for name in names},
        TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL: {
            name: float(pooled[name].median()) for name in names
        },
    }
    cold = pooled.loc[:, list(names) + ["relative_l1_percent", "ensemble", "draw"]]
    cold = cold.replace([np.inf, -np.inf], np.nan).dropna()
    return points, cold


def _grid_values(
    problem: Any,
    names: Sequence[str],
    x_values: np.ndarray,
    y_values: np.ndarray,
    status_path: Path,
    key: str,
) -> tuple[np.ndarray, dict[str, int]]:
    values = np.full((len(y_values), len(x_values)), np.nan, dtype=float)
    errors: dict[str, int] = {}
    for row_index, y_value in enumerate(y_values):
        for column_index, x_value in enumerate(x_values):
            parameters = {names[0]: float(x_value), names[1]: float(y_value)}
            try:
                score = objective.score_parameters(problem, parameters)
                value = float(score["relative_l1_percent"])
                if math.isfinite(value):
                    values[row_index, column_index] = value
                else:
                    errors["non_finite"] = errors.get("non_finite", 0) + 1
            except Exception as error:  # every invalid grid node remains auditable
                name = type(error).__name__
                errors[name] = errors.get(name, 0) + 1
        if row_index % 10 == 0 or row_index + 1 == len(y_values):
            _atomic_json(
                status_path,
                {
                    "candidate_key": key,
                    "status": "evaluating",
                    "rows_complete": row_index + 1,
                    "rows_total": len(y_values),
                    "progress_percent": round(
                        100.0 * (row_index + 1) / len(y_values), 2
                    ),
                    "invalid_nodes": sum(errors.values()),
                },
            )
    return values, errors


def _grid_chunk(task: Mapping[str, Any]) -> tuple[int, np.ndarray, dict[str, int]]:
    source = Path(task["source"])
    case = _read_json(Path(task["case_path"]))
    key = str(task["key"])
    chunk_id = int(task["chunk_id"])
    start = int(task["start"])
    names = [str(name) for name in task["names"]]
    x_values = np.asarray(task["x_values"], dtype=float)
    y_values = np.asarray(task["y_values"], dtype=float)
    chunk_root = Path(task["runtime_root"]) / f"chunk_{chunk_id:03d}"
    problem = runtime.build_problem(source, case, chunk_root / "runtime")
    values, errors = _grid_values(
        problem,
        names,
        x_values,
        y_values,
        chunk_root / "status.json",
        key,
    )
    return start, values, errors


def _parallel_grid_values(
    *,
    source: Path,
    case_path: Path,
    runtime_root: Path,
    key: str,
    names: Sequence[str],
    x_values: np.ndarray,
    y_values: np.ndarray,
    workers: int,
    status_path: Path,
) -> tuple[np.ndarray, dict[str, int]]:
    indices = [
        part for part in np.array_split(np.arange(len(y_values)), workers) if len(part)
    ]
    tasks = [
        {
            "source": str(source),
            "case_path": str(case_path),
            "runtime_root": str(runtime_root),
            "key": key,
            "chunk_id": chunk_id,
            "start": int(part[0]),
            "names": list(names),
            "x_values": x_values.tolist(),
            "y_values": y_values[part].tolist(),
        }
        for chunk_id, part in enumerate(indices, start=1)
    ]
    values = np.full((len(y_values), len(x_values)), np.nan, dtype=float)
    errors: dict[str, int] = {}
    with ProcessPoolExecutor(max_workers=len(tasks)) as executor:
        futures = [executor.submit(_grid_chunk, task) for task in tasks]
        for complete, future in enumerate(as_completed(futures), start=1):
            start, chunk, chunk_errors = future.result()
            values[start : start + len(chunk)] = chunk
            for name, count in chunk_errors.items():
                errors[name] = errors.get(name, 0) + count
            _atomic_json(
                status_path,
                {
                    "candidate_key": key,
                    "status": "evaluating_parallel_chunks",
                    "chunks_complete": complete,
                    "chunks_total": len(tasks),
                    "progress_percent": round(100.0 * complete / len(tasks), 2),
                    "invalid_nodes": sum(errors.values()),
                },
            )
    return values, errors


def _plot_markers(
    axis: Any,
    names: Sequence[str],
    points: Mapping[str, Mapping[str, float]],
) -> None:
    styles = {
        PUBLISHED_LABEL: ("o", "white"),
        BEST_TARGET_TEMPERATURE_DRAW_LABEL: ("*", "red"),
        TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL: ("D", "cyan"),
    }
    for label, point in points.items():
        if label.startswith("Direct L1"):
            marker, color = "X", "darkorange"
        elif label.startswith("Direct χ²"):
            marker, color = "P", "lime"
        else:
            marker, color = styles[label]
        axis.scatter(
            [point[names[0]]],
            [point[names[1]]],
            marker=marker,
            s=85 if marker in {"*", "X", "P"} else 42,
            c=color,
            edgecolors="black",
            linewidths=0.8,
            label=label,
            zorder=5,
        )


def _finite_scale(values: np.ndarray) -> tuple[np.ndarray, float, float]:
    finite = values[np.isfinite(values)]
    positive = finite[finite > 0.0]
    if not len(positive):
        raise ValueError("objective surface contains no finite positive value")
    lower = max(float(np.min(positive)), 1.0e-6)
    upper = max(lower * 1.01, float(np.percentile(positive, 99.0)))
    return finite, lower, upper


def _zoom_limits(
    x_values: np.ndarray, y_values: np.ndarray, values: np.ndarray
) -> tuple[tuple[float, float], tuple[float, float], float]:
    finite = values[np.isfinite(values)]
    threshold = float(np.percentile(finite, 5.0))
    rows, columns = np.where(np.isfinite(values) & (values <= threshold))
    if not len(rows):
        return (x_values[0], x_values[-1]), (y_values[0], y_values[-1]), threshold
    padding = 4
    left = max(0, int(columns.min()) - padding)
    right = min(len(x_values) - 1, int(columns.max()) + padding)
    bottom = max(0, int(rows.min()) - padding)
    top = min(len(y_values) - 1, int(rows.max()) + padding)
    return (
        (float(x_values[left]), float(x_values[right])),
        (float(y_values[bottom]), float(y_values[top])),
        threshold,
    )


def _solution_zoom_limits(
    x_values: np.ndarray,
    y_values: np.ndarray,
    points: Mapping[str, Mapping[str, float]],
    names: Sequence[str],
    cold_samples: pd.DataFrame,
) -> tuple[tuple[float, float], tuple[float, float]]:
    x_coordinates = [
        float(point[names[0]])
        for label, point in points.items()
        if label != TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL
    ]
    y_coordinates = [
        float(point[names[1]])
        for label, point in points.items()
        if label != TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL
    ]
    minimum_cold = float(cold_samples["relative_l1_percent"].min())
    good_cold = cold_samples.loc[
        cold_samples["relative_l1_percent"] <= minimum_cold + 2.0
    ]
    x_coordinates.extend(good_cold[names[0]].astype(float).tolist())
    y_coordinates.extend(good_cold[names[1]].astype(float).tolist())

    def limits(coordinates: Sequence[float], domain: np.ndarray) -> tuple[float, float]:
        domain_low, domain_high = float(domain[0]), float(domain[-1])
        domain_width = domain_high - domain_low
        low, high = min(coordinates), max(coordinates)
        span = max(high - low, 0.02 * domain_width)
        padding = max(0.25 * span, 0.005 * domain_width)
        return max(domain_low, low - padding), min(domain_high, high + padding)

    return limits(x_coordinates, x_values), limits(y_coordinates, y_values)


def _draw_surface(
    destination: Path,
    key: str,
    result: Mapping[str, Any],
    names: Sequence[str],
    x_values: np.ndarray,
    y_values: np.ndarray,
    values: np.ndarray,
    points: Mapping[str, Mapping[str, float]],
    cold_samples: pd.DataFrame,
) -> dict[str, float | list[float]]:
    finite, lower, upper = _finite_scale(values)
    zoom_x, zoom_y, low_threshold = _zoom_limits(x_values, y_values, values)
    solution_x, solution_y = _solution_zoom_limits(
        x_values, y_values, points, names, cold_samples
    )
    low_cap = max(lower * 1.01, float(np.percentile(finite, 10.0)))
    figure, axes_grid = plt.subplots(2, 2, figsize=(12.2, 9.3), constrained_layout=True)
    axes = list(axes_grid.flat)
    full = axes[0].pcolormesh(
        x_values,
        y_values,
        values,
        shading="auto",
        cmap="viridis_r",
        norm=LogNorm(vmin=lower, vmax=upper),
    )
    figure.colorbar(full, ax=axes[0], label=RELATIVE_L1_LOG_SCALE_LABEL)
    axes[0].set_title("Full physical domain")
    clipped = np.minimum(values, low_cap)
    low = axes[1].pcolormesh(
        x_values,
        y_values,
        clipped,
        shading="auto",
        cmap="viridis_r",
        norm=Normalize(vmin=lower, vmax=low_cap),
    )
    figure.colorbar(low, ax=axes[1], label=f"J (%) clipped at {low_cap:.3g}")
    axes[1].set_title("Low objective values over the full domain")
    zoom = axes[2].pcolormesh(
        x_values,
        y_values,
        values,
        shading="auto",
        cmap="viridis_r",
        norm=LogNorm(vmin=lower, vmax=upper),
    )
    figure.colorbar(zoom, ax=axes[2], label=RELATIVE_L1_LOG_SCALE_LABEL)
    axes[2].set_xlim(*zoom_x)
    axes[2].set_ylim(*zoom_y)
    axes[2].set_title(f"Automatic zoom — lowest 5% (J ≤ {low_threshold:.3g})")
    solution = axes[3].pcolormesh(
        x_values,
        y_values,
        values,
        shading="auto",
        cmap="viridis_r",
        norm=LogNorm(vmin=lower, vmax=upper),
    )
    figure.colorbar(solution, ax=axes[3], label=RELATIVE_L1_LOG_SCALE_LABEL)
    axes[3].set_xlim(*solution_x)
    axes[3].set_ylim(*solution_y)
    axes[3].set_title("Zoom — direct solutions and best target-temperature draw")
    for axis in axes:
        axis.set_xlabel(names[0])
        axis.set_ylabel(names[1])
        axis.scatter(
            cold_samples[names[0]],
            cold_samples[names[1]],
            marker=".",
            s=5,
            c="white",
            edgecolors="none",
            alpha=0.16,
            label="Target-temperature draws",
            rasterized=True,
            zorder=4,
        )
        _plot_markers(axis, names, points)
        axis.grid(alpha=0.15)
    axes[0].legend(loc="best", fontsize=8)
    figure.suptitle(
        f"{key} — {result['lpm_name']} — {result['final_class']}\n"
        f"tracers: {result['tracers']} — full objective grid "
        f"{len(x_values)}×{len(y_values)}"
    )
    temporary = destination.with_name(destination.stem + ".tmp.png")
    figure.savefig(temporary, dpi=180)
    plt.close(figure)
    temporary.replace(destination)
    return {
        "display_log_vmin": lower,
        "display_log_vmax": upper,
        "display_low_cap": low_cap,
        "zoom_x": list(zoom_x),
        "zoom_y": list(zoom_y),
        "zoom_threshold": low_threshold,
        "solution_zoom_x": list(solution_x),
        "solution_zoom_y": list(solution_y),
    }


def _draw_chain_surface(
    destination: Path,
    key: str,
    result: Mapping[str, Any],
    names: Sequence[str],
    x_values: np.ndarray,
    y_values: np.ndarray,
    values: np.ndarray,
    points: Mapping[str, Mapping[str, float]],
    cold_samples: pd.DataFrame,
) -> None:
    """Show each retained cold chain separately on one common objective view."""
    _, lower, upper = _finite_scale(values)
    zoom_x, zoom_y, low_threshold = _zoom_limits(x_values, y_values, values)
    ensembles = sorted(cold_samples["ensemble"].astype(int).unique())
    columns = 3
    rows = math.ceil(len(ensembles) / columns)
    figure, axes = plt.subplots(
        rows,
        columns,
        figsize=(18.0, 5.2 * rows),
        constrained_layout=True,
        squeeze=False,
        sharex=True,
        sharey=True,
    )
    colors = plt.get_cmap("tab10")(np.linspace(0.0, 0.9, len(ensembles)))
    direct_and_best = {
        label: point
        for label, point in points.items()
        if label == BEST_TARGET_TEMPERATURE_DRAW_LABEL or label.startswith("Direct")
    }
    surface = None
    for axis, ensemble, color in zip(axes.flat, ensembles, colors, strict=False):
        surface = axis.pcolormesh(
            x_values,
            y_values,
            values,
            shading="auto",
            cmap="viridis_r",
            norm=LogNorm(vmin=lower, vmax=upper),
        )
        chain = cold_samples.loc[cold_samples["ensemble"].eq(ensemble)]
        axis.scatter(
            chain[names[0]],
            chain[names[1]],
            marker=".",
            s=8,
            c=[color],
            edgecolors="none",
            alpha=0.46,
            rasterized=True,
            zorder=4,
        )
        _plot_markers(axis, names, direct_and_best)
        axis.set_xlim(*zoom_x)
        axis.set_ylim(*zoom_y)
        axis.set_xlabel(names[0])
        axis.set_ylabel(names[1])
        axis.set_title(
            f"Ensemble {ensemble} — n={len(chain)}\n"
            f"J min={chain['relative_l1_percent'].min():.3g}, "
            f"median={chain['relative_l1_percent'].median():.3g}"
        )
        axis.grid(alpha=0.15)
    for axis in list(axes.flat)[len(ensembles) :]:
        axis.set_visible(False)
    if surface is not None:
        figure.colorbar(
            surface,
            ax=list(axes.flat[: len(ensembles)]),
            label=RELATIVE_L1_LOG_SCALE_LABEL,
            shrink=0.8,
        )
    figure.suptitle(
        f"{key} — target-temperature chains shown separately on the "
        f"objective surface\n"
        f"same window for all six ensembles: lowest 5% "
        f"(J ≤ {low_threshold:.3g}) — {result['final_class']}"
    )
    temporary = destination.with_name(destination.stem + ".tmp.png")
    figure.savefig(temporary, dpi=180)
    plt.close(figure)
    temporary.replace(destination)


def _chain_summary(
    cold_samples: pd.DataFrame,
    names: Sequence[str],
    ranges: Mapping[str, Sequence[float]],
) -> pd.DataFrame:
    global_minimum = float(cold_samples["relative_l1_percent"].min())
    rows: list[dict[str, float | int]] = []
    for ensemble, chain in cold_samples.groupby("ensemble", sort=True):
        midpoint = max(1, len(chain) // 2)
        first = chain.iloc[:midpoint]
        second = chain.iloc[midpoint:]
        row: dict[str, float | int] = {
            "ensemble": int(ensemble),
            "retained_draws": len(chain),
            "minimum_relative_l1_percent": float(chain["relative_l1_percent"].min()),
            "median_relative_l1_percent": float(chain["relative_l1_percent"].median()),
            "fraction_within_global_min_plus_2": float(
                (chain["relative_l1_percent"] <= global_minimum + 2.0).mean()
            ),
        }
        for name in names:
            width = float(ranges[name][1]) - float(ranges[name][0])
            row[f"{name}_q05"] = float(chain[name].quantile(0.05))
            row[f"{name}_median"] = float(chain[name].median())
            row[f"{name}_q95"] = float(chain[name].quantile(0.95))
            row[f"{name}_early_late_shift_fraction_of_range"] = float(
                abs(second[name].median() - first[name].median()) / width
            )
        rows.append(row)
    return pd.DataFrame(rows)


def _evaluate_special_points(
    problem: Any, points: Mapping[str, Mapping[str, float]]
) -> dict[str, float]:
    return {
        label: float(objective.score_parameters(problem, point)["relative_l1_percent"])
        for label, point in points.items()
    }


def reconstruct_case(task: Mapping[str, Any]) -> dict[str, Any]:
    campaign = Path(task["campaign"])
    source = Path(task["source"])
    output = Path(task["output"])
    key = str(task["key"])
    resolution = int(task["resolution"])
    grid_workers = int(task.get("grid_workers", 1))
    case_output = output / key
    case_output.mkdir(parents=True, exist_ok=True)
    status_path = case_output / "status.json"
    complete_path = case_output / "surface_metadata.json"
    figure_path = case_output / "objective_surface_full.png"
    chain_figure_path = case_output / "objective_surface_by_chain.png"
    chain_summary_path = case_output / "cold_chain_summary.csv"
    grid_path = case_output / "objective_surface_grid.npz"
    previous = _read_json(complete_path) if complete_path.is_file() else {}
    if (
        previous.get("format_version") == 8
        and figure_path.is_file()
        and chain_figure_path.is_file()
        and chain_summary_path.is_file()
        and grid_path.is_file()
    ):
        return previous
    started = time.perf_counter()
    _atomic_json(status_path, {"candidate_key": key, "status": "building_problem"})
    case_path, input_variant = _effective_case_path(source, key)
    case = _read_json(case_path)
    result = _read_json(campaign / "cases" / key / "result.json")
    names, ranges = _parameter_contract(campaign, key)
    problem = runtime.build_problem(source, case, case_output / "runtime")
    if grid_path.is_file():
        with np.load(grid_path) as archive:
            x_values = np.array(archive["x"], copy=True)
            y_values = np.array(archive["y"], copy=True)
            values = np.array(archive["objective_relative_l1_percent"], copy=True)
        errors = cast(dict[str, int], previous.get("error_types", {}))
    else:
        x_values = np.linspace(*ranges[names[0]], resolution)
        y_values = np.linspace(*ranges[names[1]], resolution)
        if grid_workers > 1:
            values, errors = _parallel_grid_values(
                source=source,
                case_path=case_path,
                runtime_root=case_output / "parallel_grid",
                key=key,
                names=names,
                x_values=x_values,
                y_values=y_values,
                workers=grid_workers,
                status_path=status_path,
            )
        else:
            values, errors = _grid_values(
                problem, names, x_values, y_values, status_path, key
            )
        temporary_grid = grid_path.with_name(grid_path.name + ".tmp.npz")
        np.savez_compressed(
            temporary_grid,
            x=x_values,
            y=y_values,
            objective_relative_l1_percent=values,
            parameter_names=np.asarray(names),
        )
        temporary_grid.replace(grid_path)
    points, cold_samples = _tempered_points(campaign, key, names, result)
    direct_audit = _resolve_direct_audit(campaign, task.get("direct_audit"))
    direct_points = _direct_points(direct_audit, key, names)
    points.update(direct_points)
    point_scores = _evaluate_special_points(problem, points)
    display = _draw_surface(
        figure_path,
        key,
        result,
        names,
        x_values,
        y_values,
        values,
        points,
        cold_samples,
    )
    _draw_chain_surface(
        chain_figure_path,
        key,
        result,
        names,
        x_values,
        y_values,
        values,
        points,
        cold_samples,
    )
    chain_summary = _chain_summary(cold_samples, names, ranges)
    temporary_chain_summary = chain_summary_path.with_name(
        chain_summary_path.name + ".tmp"
    )
    chain_summary.to_csv(temporary_chain_summary, index=False)
    temporary_chain_summary.replace(chain_summary_path)
    minimum_index = np.unravel_index(np.nanargmin(values), values.shape)
    metadata: dict[str, Any] = {
        "format_version": 8,
        "candidate_key": key,
        "status": "complete",
        "lpm_name": result["lpm_name"],
        "final_class": result["final_class"],
        "tracers": result["tracers"],
        "input_variant": input_variant,
        "case_path": str(case_path),
        "case_sha256": sha256_file(case_path),
        "parameter_names": names,
        "parameter_ranges": ranges,
        "resolution": resolution,
        "grid_nodes": int(values.size),
        "finite_nodes": int(np.isfinite(values).sum()),
        "invalid_nodes": int((~np.isfinite(values)).sum()),
        "error_types": errors,
        "grid_minimum_relative_l1_percent": float(values[minimum_index]),
        "grid_minimum_parameters": {
            names[0]: float(x_values[minimum_index[1]]),
            names[1]: float(y_values[minimum_index[0]]),
        },
        "special_points": points,
        "special_point_objectives": point_scores,
        "direct_audit": str(direct_audit) if direct_audit is not None else None,
        "direct_points": direct_points,
        "runtime_seconds": time.perf_counter() - started,
        "figure": str(figure_path),
        "chain_figure": str(chain_figure_path),
        "chain_summary": str(chain_summary_path),
        "grid": str(grid_path),
        **display,
    }
    _atomic_json(complete_path, metadata)
    _atomic_json(status_path, metadata)
    (case_output / "failure.json").unlink(missing_ok=True)
    return metadata


def redraw_cached_case(*, campaign: Path, output: Path, key: str) -> Path:
    """Redraw one completed surface exclusively from its cached grid and chains.

    This documentation maintenance path does not build a forward problem or
    evaluate any new objective-grid node.
    """
    case_output = output / key
    metadata = _read_json(case_output / "surface_metadata.json")
    grid_path = case_output / "objective_surface_grid.npz"
    with np.load(grid_path) as archive:
        x_values = np.array(archive["x"], copy=True)
        y_values = np.array(archive["y"], copy=True)
        values = np.array(archive["objective_relative_l1_percent"], copy=True)
    names = [str(value) for value in metadata["parameter_names"]]
    result = _read_json(campaign / "cases" / key / "result.json")
    points, cold_samples = _tempered_points(campaign, key, names, result)
    direct_points = cast(dict[str, dict[str, float]], metadata["direct_points"])
    points.update(direct_points)
    destination = case_output / "objective_surface_full.png"
    _draw_surface(
        destination,
        key,
        result,
        names,
        x_values,
        y_values,
        values,
        points,
        cold_samples,
    )
    return destination


def _summary_frame(rows: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    def direct_score(row: Mapping[str, Any], prefix: str) -> float:
        scores = cast(Mapping[str, float], row["special_point_objectives"])
        return next(
            (
                float(value)
                for label, value in scores.items()
                if label.startswith(prefix)
            ),
            math.nan,
        )

    return pd.DataFrame(
        [
            {
                "candidate_key": row["candidate_key"],
                "lpm_name": row["lpm_name"],
                "final_class": row["final_class"],
                "tracers": row["tracers"],
                "resolution": row["resolution"],
                "grid_nodes": row["grid_nodes"],
                "invalid_nodes": row["invalid_nodes"],
                "grid_minimum_relative_l1_percent": row[
                    "grid_minimum_relative_l1_percent"
                ],
                "published_relative_l1_percent": row["special_point_objectives"][
                    PUBLISHED_LABEL
                ],
                "best_target_temperature_draw_relative_l1_percent": row[
                    "special_point_objectives"
                ][BEST_TARGET_TEMPERATURE_DRAW_LABEL],
                "target_temperature_posterior_median_relative_l1_percent": row[
                    "special_point_objectives"
                ][TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL],
                "direct_l1_relative_l1_percent": direct_score(row, "Direct L1"),
                "direct_chi2_relative_l1_percent": direct_score(row, "Direct χ²"),
                "runtime_seconds": row["runtime_seconds"],
                "figure": row["figure"],
                "chain_figure": row["chain_figure"],
                "chain_summary": row["chain_summary"],
                "grid": row["grid"],
            }
            for row in rows
        ]
    ).sort_values("candidate_key")


def _readme(frame: pd.DataFrame, resolution: int) -> str:
    lines = [
        "# Complete 2D objective surfaces",
        "",
        f"Each map evaluates the exact objective on a {resolution}×{resolution} "
        "physical grid spanning the full calibration bounds.",
        "",
        "The four panels show the full domain on a logarithmic scale, low "
        "objective values over that domain, an automatic zoom, and a close-up "
        "centered on the solutions. The white cloud represents target-temperature "
        "draws. A second figure separates the six target-temperature chains over "
        "a common window of the objective valley to show their coverage and "
        "mixing. Markers identify the published parameters, the direct L1 and "
        "χ² solutions, the best target-temperature draw, and the "
        "target-temperature posterior median.",
        "",
        "| Case | LPM | Class | Direct L1 J (%) | Direct χ² J (%) | Minimum "
        "target-temperature J (%) | Surface | Target-temperature chains | Data |",
        "|---|---|---|---:|---:|---:|---|---|---|",
    ]
    for row in frame.itertuples(index=False):
        lines.append(
            f"| `{row.candidate_key}` | {row.lpm_name} | {row.final_class} | "
            f"{row.direct_l1_relative_l1_percent:.6g} | "
            f"{row.direct_chi2_relative_l1_percent:.6g} | "
            f"{row.best_target_temperature_draw_relative_l1_percent:.6g} | "
            f"[{row.candidate_key}/objective_surface_full.png]({row.candidate_key}/objective_surface_full.png) | "
            f"[{row.candidate_key}/objective_surface_by_chain.png]({row.candidate_key}/objective_surface_by_chain.png) | "
            f"[{row.candidate_key}/objective_surface_grid.npz]({row.candidate_key}/objective_surface_grid.npz) |"
        )
    lines.extend(
        [
            "",
            "> A grid, even a fine one, is not an optimizer: a sampled minimum "
            "between grid nodes can be lower than the grid minimum. The NPZ files "
            "retain the axes and all objective values for subsequent analyses.",
            "",
        ]
    )
    return "\n".join(lines)


def _record_failure(
    output: Path, task: Mapping[str, Any], error: BaseException
) -> None:
    _atomic_json(
        output / str(task["key"]) / "failure.json",
        {
            "candidate_key": task["key"],
            "error_type": type(error).__name__,
            "error": str(error),
            "traceback": traceback.format_exc(),
        },
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--direct-audit", type=Path)
    parser.add_argument("--keys", nargs="+", required=True)
    parser.add_argument("--resolution", type=int, default=301)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--grid-workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.resolution < 21:
        parser.error("resolution must be at least 21")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    tasks = [
        {
            "campaign": str(args.campaign.resolve()),
            "source": str(args.source.resolve()),
            "output": str(output),
            "key": key,
            "resolution": args.resolution,
            "grid_workers": max(1, args.grid_workers),
            "direct_audit": (
                str(args.direct_audit.resolve()) if args.direct_audit else None
            ),
        }
        for key in args.keys
    ]
    rows = []
    failures = []
    if len(tasks) == 1:
        task = tasks[0]
        try:
            rows.append(reconstruct_case(task))
        except BaseException as error:
            failures.append(str(task["key"]))
            _record_failure(output, task, error)
    else:
        with ProcessPoolExecutor(max_workers=min(args.workers, len(tasks))) as executor:
            futures = {executor.submit(reconstruct_case, task): task for task in tasks}
            for future in as_completed(futures):
                task = futures[future]
                try:
                    rows.append(future.result())
                except BaseException as error:
                    failures.append(str(task["key"]))
                    _record_failure(output, task, error)
    if rows:
        frame = _summary_frame(rows)
        temporary = output / "summary.csv.tmp"
        frame.to_csv(temporary, index=False)
        temporary.replace(output / "summary.csv")
        _atomic_text(output / "README.md", _readme(frame, args.resolution))
    _atomic_json(
        output / "status.json",
        {
            "status": "complete" if not failures else "incomplete",
            "complete": len(rows),
            "expected": len(tasks),
            "failures": failures,
            "resolution": args.resolution,
            "workers": min(args.workers, len(tasks)),
            "grid_workers": max(1, args.grid_workers),
        },
    )
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
