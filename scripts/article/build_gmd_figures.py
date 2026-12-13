# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Regenerate the two selected GMD figures from archived numerical results.

This is the only maintained builder for the final USGS objective/MCMC figure
and the final monochrome B1 comparison. It is intentionally independent of all
revision-* scripts and performs post-processing only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import dataclass
from glob import glob
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence, cast

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from PIL import Image
from PIL import __version__ as pillow_version

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

SCRIPT_PATH = Path(__file__).resolve()
REPOSITORY_ROOT = SCRIPT_PATH.parents[2]
BUNDLE_ROOT = REPOSITORY_ROOT / "article" / "figure-proposals" / "gmd-v1.1" / "final"
HERE = BUNDLE_ROOT
DEFAULT_SOURCES = HERE / "figure_sources.json"
DEFAULT_OUTPUT = HERE / "outputs"
DATA_DIR = HERE / "data"
CAPTIONS_PATH = HERE / "captions.md"
REPORT_PATH = HERE / "BUILD_REPORT.md"

PNG_DPI = 600
MAX_DISPLAY_DRAWS = 2500
PDF_SIZE_LIMIT = 2 * 1024 * 1024
RASTER_SIZE_LIMIT = 5 * 1024 * 1024
MINIMUM_WIDTH_MM = 80.0
MCMC_COLOR = "#1B1B1B"
L1_COLOR = "#D62728"


def portable_path(path: Path) -> str:
    """Return a stable POSIX path for files shipped with this figure bundle."""

    resolved = path.resolve()
    try:
        return resolved.relative_to(HERE).as_posix()
    except ValueError:
        try:
            return resolved.relative_to(REPOSITORY_ROOT).as_posix()
        except ValueError:
            return str(resolved)


PUBLICATION_STYLE: dict[str, Any] = {
    "font.family": "sans-serif",
    "font.size": 9.5,
    "axes.labelsize": 9.5,
    "axes.titlesize": 9.0,
    "xtick.labelsize": 9.0,
    "ytick.labelsize": 9.0,
    "legend.fontsize": 8.0,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
}
plt.rcParams.update(cast(Any, PUBLICATION_STYLE))


@dataclass(frozen=True)
class PanelSpec:
    key: str
    title: str
    x_label: str
    y_label: str
    x_limits: tuple[float, float]
    y_limits: tuple[float, float]
    x_ticks: tuple[float, ...]
    y_ticks: tuple[float, ...]


@dataclass(frozen=True)
class SourceSpec:
    key: str
    grid: Path
    metadata: Path
    chains: tuple[Path, ...]
    mcmc_stage: str
    mcmc_algorithm: str


@dataclass(frozen=True)
class CaseData:
    source: SourceSpec
    metadata: Mapping[str, Any]
    parameter_names: tuple[str, str]
    x: np.ndarray
    y: np.ndarray
    objective: np.ndarray
    draws: pd.DataFrame
    l1_optimum: Mapping[str, float]
    l1_method: str


PANELS = (
    PanelSpec(
        key="BISCPAS1-31__L31",
        title=r"DM $\cdot$ $^3$H + $^3$He(trit) + $^{14}$C",
        x_label=r"$\tau$ (yr)",
        y_label=r"$DP$ (-)",
        x_limits=(0.0, 40.0),
        y_limits=(0.0, 10.0),
        x_ticks=(0.0, 20.0, 40.0),
        y_ticks=(0.0, 5.0, 10.0),
    ),
    PanelSpec(
        key="GLACPAS1-52__L686",
        title=r"BMM-EPM-DM $\cdot$ $^3$H + $^{14}$C",
        x_label=r"$f_1$ (-)",
        y_label=r"$\tau_2$ ($10^3$ yr)",
        x_limits=(0.0, 1.0),
        y_limits=(0.0, 26136.13885882623),
        x_ticks=(0.0, 0.5, 1.0),
        y_ticks=(5000.0, 15000.0, 25000.0),
    ),
    PanelSpec(
        key="CLOWPAS1-59__L321",
        title=r"EPM $\cdot$ $^3$H + $^{14}$C",
        x_label=r"$\tau$ (yr)",
        y_label=r"$r$ (-)",
        x_limits=(0.0, 150.0),
        y_limits=(0.0, 10.0),
        x_ticks=(0.0, 75.0, 150.0),
        y_ticks=(0.0, 5.0, 10.0),
    ),
)


def mm(value: float) -> float:
    """Convert millimetres to inches for Matplotlib."""
    return value / 25.4


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return value


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def resolve_path(raw: str, config_directory: Path) -> Path:
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = config_directory / candidate
    return candidate.resolve()


def load_source_specs(config_path: Path) -> tuple[dict[str, SourceSpec], Path]:
    config = read_json(config_path)
    config_directory = config_path.resolve().parent
    b1_path = resolve_path(str(config["b1_results"]), config_directory)
    if not b1_path.is_file():
        raise FileNotFoundError(b1_path)

    raw_cases = config.get("usgs_cases")
    if not isinstance(raw_cases, dict):
        raise TypeError("figure_sources.json must contain an 'usgs_cases' object")

    sources: dict[str, SourceSpec] = {}
    for panel in PANELS:
        raw = raw_cases.get(panel.key)
        if not isinstance(raw, dict):
            raise KeyError(f"Missing source configuration for {panel.key}")
        grid = resolve_path(str(raw["grid"]), config_directory)
        metadata = resolve_path(str(raw["metadata"]), config_directory)
        chain_pattern = str(raw["chain_glob"])
        pattern_path = Path(chain_pattern)
        if not pattern_path.is_absolute():
            chain_pattern = str(config_directory / pattern_path)
        chains = tuple(Path(value).resolve() for value in sorted(glob(chain_pattern)))
        if not grid.is_file():
            raise FileNotFoundError(grid)
        if not metadata.is_file():
            raise FileNotFoundError(metadata)
        if len(chains) != 6 or any(not path.is_file() for path in chains):
            raise ValueError(
                f"Expected six retained cold chains for {panel.key}, found {len(chains)}"
            )
        sources[panel.key] = SourceSpec(
            key=panel.key,
            grid=grid,
            metadata=metadata,
            chains=chains,
            mcmc_stage=str(raw["mcmc_stage"]),
            mcmc_algorithm=str(raw["mcmc_algorithm"]),
        )
    return sources, b1_path


def read_draws(chain_files: Sequence[Path], names: Sequence[str]) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for chain_index, path in enumerate(chain_files, start=1):
        header = pd.read_csv(path, nrows=0)
        columns = list(names)
        if "relative_l1_percent" in header.columns:
            columns.append("relative_l1_percent")
        frame = pd.read_csv(path, usecols=cast(Any, columns))
        frame["chain"] = chain_index
        frames.append(frame)
    draws = pd.concat(frames, ignore_index=True)
    for name in names:
        draws[name] = pd.to_numeric(draws[name], errors="coerce")
    draws = draws.dropna(subset=list(names)).reset_index(drop=True)
    if draws.empty:
        raise ValueError("The retained cold chains contain no finite parameter draws")
    return draws


def direct_l1_method(label: str) -> str:
    if "(" in label and label.endswith(")"):
        return label.rsplit("(", 1)[1][:-1]
    return label


def load_case(source: SourceSpec) -> CaseData:
    metadata = read_json(source.metadata)
    if str(metadata.get("candidate_key")) != source.key:
        raise ValueError(f"Metadata key mismatch for {source.key}")
    with np.load(source.grid) as archive:
        names = tuple(str(value) for value in archive["parameter_names"])
        if len(names) != 2:
            raise ValueError(f"Expected two parameters for {source.key}, found {names}")
        x = np.asarray(archive["x"], dtype=float)
        y = np.asarray(archive["y"], dtype=float)
        objective = np.asarray(archive["objective_relative_l1_percent"], dtype=float)
    if objective.shape != (len(y), len(x)):
        raise ValueError(f"Objective-grid shape mismatch for {source.key}")
    if not np.any(np.isfinite(objective) & (objective > 0.0)):
        raise ValueError(f"No finite positive objective values for {source.key}")

    draws = read_draws(source.chains, names)
    label = next(
        str(value)
        for value in metadata["direct_points"]
        if str(value).startswith("Direct L1")
    )
    point = {name: float(metadata["direct_points"][label][name]) for name in names}
    return CaseData(
        source=source,
        metadata=metadata,
        parameter_names=(names[0], names[1]),
        x=x,
        y=y,
        objective=objective,
        draws=draws,
        l1_optimum=point,
        l1_method=direct_l1_method(label),
    )


def display_indices(count: int) -> np.ndarray:
    if count <= MAX_DISPLAY_DRAWS:
        return np.arange(count, dtype=int)
    return np.linspace(0, count - 1, MAX_DISPLAY_DRAWS, dtype=int)


def assert_minimum_text_size(figure: Figure, minimum: float) -> None:
    undersized = [
        (text.get_text(), float(text.get_fontsize()))
        for text in figure.findobj(match=Text)
        if text.get_visible()
        and text.get_text().strip()
        and float(text.get_fontsize()) < minimum
    ]
    if undersized:
        details = ", ".join(f"{text!r}: {size:g} pt" for text, size in undersized)
        raise ValueError(f"Visible text below {minimum:g} pt: {details}")


def save_figure(
    figure: Figure,
    output_directory: Path,
    stem: str,
    *,
    minimum_text_size: float,
) -> tuple[Path, Path]:
    output_directory.mkdir(parents=True, exist_ok=True)
    figure.canvas.draw()
    assert_minimum_text_size(figure, minimum_text_size)
    pdf = output_directory / f"{stem}.pdf"
    png = output_directory / f"{stem}.png"
    options = {"facecolor": "white", "bbox_inches": None}
    # Omit volatile timestamps so identical inputs and a fixed plotting stack
    # produce byte-identical release files.
    figure.savefig(
        pdf,
        dpi=PNG_DPI,
        metadata={"CreationDate": None, "ModDate": None},
        **options,
    )
    figure.savefig(
        png,
        dpi=PNG_DPI,
        metadata={"Software": "PyAges final GMD figure builder"},
        **options,
    )
    plt.close(figure)
    return pdf, png


def short_colorbar_tick(value: float, _: int) -> str:
    if value >= 100.0:
        return f"{value:.0f}"
    if value >= 10.0:
        return f"{value:.1f}"
    return f"{value:.2g}"


def add_usgs_legend(axis: Axes) -> None:
    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            color=MCMC_COLOR,
            markeredgewidth=0.0,
            markersize=3.0,
        ),
        Line2D(
            [0],
            [0],
            marker="x",
            linestyle="none",
            color=L1_COLOR,
            markeredgewidth=1.1,
            markersize=3.8,
        ),
    ]
    axis.legend(
        handles,
        ["MCMC", "Optimum L1"],
        loc="upper right",
        bbox_to_anchor=(0.975, 0.975),
        frameon=True,
        fancybox=False,
        framealpha=0.90,
        facecolor="white",
        edgecolor="#555555",
        fontsize=8.0,
        borderpad=0.24,
        labelspacing=0.16,
        handlelength=0.8,
        handletextpad=0.35,
    )


def plot_usgs_panel(
    axis: Axes,
    case: CaseData,
    panel: PanelSpec,
    letter: str,
    *,
    norm: LogNorm,
    levels: np.ndarray,
    show_legend: bool,
) -> tuple[Any, dict[str, Any]]:
    surface = axis.contourf(
        case.x,
        case.y,
        case.objective,
        levels=levels,
        cmap="viridis_r",
        norm=norm,
        extend="max",
        antialiased=False,
    )
    surface.set_edgecolor("face")
    surface.set_linewidth(0.08)

    selected_rows = display_indices(len(case.draws))
    displayed = case.draws.iloc[selected_rows]
    x_name, y_name = case.parameter_names
    axis.scatter(
        displayed[x_name],
        displayed[y_name],
        s=3.2,
        marker="o",
        c=MCMC_COLOR,
        alpha=0.62,
        linewidths=0.0,
        zorder=6,
    )
    axis.scatter(
        [case.l1_optimum[x_name]],
        [case.l1_optimum[y_name]],
        marker="x",
        s=20,
        c=L1_COLOR,
        linewidths=1.25,
        zorder=10,
    )

    axis.set_xlim(*panel.x_limits)
    axis.set_ylim(*panel.y_limits)
    axis.set_xticks(panel.x_ticks)
    axis.set_yticks(panel.y_ticks)
    axis.set_xlabel(panel.x_label)
    axis.set_ylabel(panel.y_label)
    if panel.key == "GLACPAS1-52__L686":
        axis.yaxis.set_major_formatter(
            FuncFormatter(lambda value, _: f"{value / 1000.0:g}")
        )
    axis.set_title(f"({letter}) {panel.title}", fontsize=9.0, pad=4.0)
    axis.grid(alpha=0.13, linewidth=0.45)
    if show_legend:
        add_usgs_legend(axis)

    visible = displayed[x_name].between(*panel.x_limits, inclusive="both") & displayed[
        y_name
    ].between(*panel.y_limits, inclusive="both")
    record = {
        "retained_finite_draws": int(len(case.draws)),
        "displayed_draws": int(len(selected_rows)),
        "displayed_inside_window": int(visible.sum()),
        "displayed_clipped": int((~visible).sum()),
        "cold_chain_files": len(case.source.chains),
        "selection_rule": (
            "equally spaced integer row indices across the concatenated final "
            "retained cold-chain draws"
        ),
        "mcmc_stage": case.source.mcmc_stage,
        "mcmc_algorithm": case.source.mcmc_algorithm,
        "direct_l1_method": case.l1_method,
    }
    return surface, record


def build_usgs_figure(
    cases: Mapping[str, CaseData], output_directory: Path
) -> tuple[list[Path], dict[str, Any]]:
    positive = [
        case.objective[np.isfinite(case.objective) & (case.objective > 0.0)]
        for case in cases.values()
    ]
    scale_minimum = min(float(values.min()) for values in positive)
    scale_maximum = max(float(np.quantile(values, 0.985)) for values in positive)
    levels = np.geomspace(scale_minimum, scale_maximum, 72)
    norm = LogNorm(vmin=scale_minimum, vmax=scale_maximum)

    figure, axes = plt.subplots(
        1, 3, figsize=(mm(180), mm(76)), constrained_layout=False
    )
    figure.subplots_adjust(left=0.075, right=0.90, top=0.84, bottom=0.20, wspace=0.40)
    records: dict[str, Any] = {}
    surface = None
    for index, (axis, panel) in enumerate(zip(axes, PANELS, strict=True)):
        surface, record = plot_usgs_panel(
            axis,
            cases[panel.key],
            panel,
            chr(ord("a") + index),
            norm=norm,
            levels=levels,
            show_legend=index == 0,
        )
        records[panel.key] = record
    if surface is None:
        raise RuntimeError("No USGS panel was drawn")

    colorbar_axis = figure.add_axes((0.923, 0.20, 0.014, 0.64))
    colorbar = figure.colorbar(
        surface,
        cax=colorbar_axis,
        ticks=np.geomspace(scale_minimum, scale_maximum, 3),
        format=FuncFormatter(short_colorbar_tick),
    )
    if colorbar.solids is not None:
        colorbar.solids.set_rasterized(False)
    colorbar.ax.set_title("L1", fontsize=9.0, pad=4.0)
    colorbar.ax.tick_params(labelsize=9.0)

    outputs = list(
        save_figure(
            figure,
            output_directory,
            "figure_usgs_objective_mcmc",
            minimum_text_size=8.0,
        )
    )
    information = {
        "physical_size_mm": [180.0, 76.0],
        "shared_log_l1_scale": [scale_minimum, scale_maximum],
        "panels": records,
    }
    return outputs, information


B1_REQUIRED_COLUMNS = {
    "case_id",
    "model",
    "l1_tau_absolute_error",
    "l2_tau_absolute_error",
    "l1_metric_relative_l1",
    "l2_metric_relative_l1",
    "l1_metric_relative_l2",
    "l2_metric_relative_l2",
    "l1_boundary_hit",
    "l2_boundary_hit",
    "l1_success",
    "l2_success",
    "l1_status",
    "l1_message",
}

B1_ABSOLUTE_TIE = 1e-12
B1_RELATIVE_TIE = 1e-9


def b1_boolean(series: pd.Series) -> pd.Series:
    """Normalize serialized optimizer success flags."""
    return series.map(
        lambda value: (
            value if isinstance(value, bool) else str(value).strip().lower() == "true"
        )
    )


def b1_tau_comparison(frame: pd.DataFrame) -> dict[str, int]:
    """Count lower-error branches using the campaign's registered tie rule."""
    l1 = frame["l1_tau_absolute_error"].to_numpy(dtype=float)
    l2 = frame["l2_tau_absolute_error"].to_numpy(dtype=float)
    scale = np.maximum(np.abs(l1), np.abs(l2))
    tolerance = np.maximum(B1_ABSOLUTE_TIE, B1_RELATIVE_TIE * scale)
    ties = np.abs(l1 - l2) <= tolerance
    return {
        "l1_lower_error": int(np.sum((l1 < l2) & ~ties)),
        "l2_lower_error": int(np.sum((l2 < l1) & ~ties)),
        "ties": int(np.sum(ties)),
    }


def audit_b1(frame: pd.DataFrame) -> dict[str, Any]:
    missing = sorted(B1_REQUIRED_COLUMNS - set(frame.columns))
    if missing:
        raise ValueError(f"B1 input lacks required columns: {missing}")
    result: dict[str, Any] = {"rows": int(len(frame)), "models": {}}
    if len(frame) != 480:
        raise ValueError(f"Expected 480 B1 rows, found {len(frame)}")
    for model in ("EPM", "DM"):
        subset = frame.loc[frame["model"].eq(model)]
        if len(subset) != 240:
            raise ValueError(f"Expected 240 {model} rows, found {len(subset)}")
        model_record: dict[str, Any] = {"rows": int(len(subset))}
        for objective in ("l1", "l2"):
            error_series = cast(pd.Series, subset[f"{objective}_tau_absolute_error"])
            values = np.asarray(
                pd.to_numeric(error_series, errors="coerce"), dtype=float
            )
            if np.any(~np.isfinite(values)) or np.any(values <= 0.0):
                raise ValueError(f"B1 {model}/{objective} has invalid log-axis errors")
            model_record[f"{objective}_minimum_error"] = float(values.min())
            model_record[f"{objective}_maximum_error"] = float(values.max())
        model_record["tau_recovery_comparison"] = b1_tau_comparison(subset)
        result["models"][model] = model_record

    result["tau_recovery_comparison"] = b1_tau_comparison(frame)
    l1_success = b1_boolean(cast(pd.Series, frame["l1_success"]))
    l2_success = b1_boolean(cast(pd.Series, frame["l2_success"]))
    retained_l1_non_success = []
    for _, row in frame.loc[~l1_success].iterrows():
        retained_l1_non_success.append(
            {
                "case_id": str(row["case_id"]),
                "status": int(row["l1_status"]),
                "message": str(row["l1_message"]),
            }
        )
    result["optimizer_status"] = {
        "l1_reported_success": int(l1_success.sum()),
        "l2_reported_success": int(l2_success.sum()),
        "retained_l1_non_success": retained_l1_non_success,
    }

    l1 = frame["l1_metric_relative_l1"].to_numpy(dtype=float)
    l2_at_l1 = frame["l2_metric_relative_l1"].to_numpy(dtype=float)
    l2 = frame["l2_metric_relative_l2"].to_numpy(dtype=float)
    l1_at_l2 = frame["l1_metric_relative_l2"].to_numpy(dtype=float)
    tolerance_l1 = np.maximum(1e-12, 1e-9 * np.maximum(np.abs(l1), np.abs(l2_at_l1)))
    tolerance_l2 = np.maximum(1e-12, 1e-9 * np.maximum(np.abs(l2), np.abs(l1_at_l2)))
    exceptions = (l1 > l2_at_l1 + tolerance_l1) | (l2 > l1_at_l2 + tolerance_l2)
    result["local_minimization_exceptions"] = int(exceptions.sum())
    result["boundary_status_encoded"] = False
    return result


def build_b1_figure(
    frame: pd.DataFrame, output_directory: Path
) -> tuple[list[Path], dict[str, Any]]:
    audit = audit_b1(frame)
    figure, axes = plt.subplots(
        1, 2, figsize=(mm(165), mm(70)), constrained_layout=False
    )
    figure.subplots_adjust(left=0.09, right=0.985, top=0.87, bottom=0.20, wspace=0.25)
    for panel_index, (axis, model) in enumerate(zip(axes, ("EPM", "DM"), strict=True)):
        subset = frame.loc[frame["model"].eq(model)]
        x = subset["l1_tau_absolute_error"].to_numpy(dtype=float)
        y = subset["l2_tau_absolute_error"].to_numpy(dtype=float)
        combined = np.concatenate((x, y))
        lower = float(combined.min()) * 0.72
        upper = float(combined.max()) * 1.38
        axis.scatter(x, y, s=16, alpha=0.60, color="#303030", edgecolors="none")
        axis.plot([lower, upper], [lower, upper], "--", color="#666666", linewidth=1.0)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlim(lower, upper)
        axis.set_ylim(lower, upper)
        axis.set_aspect("equal", adjustable="box")
        axis.set_xlabel("L1")
        axis.set_ylabel("L2")
        axis.set_title(
            f"({chr(ord('a') + panel_index)}) {model}", fontsize=9.5, pad=4.0
        )
        axis.grid(which="both", alpha=0.16, linewidth=0.45)

    outputs = list(
        save_figure(
            figure,
            output_directory,
            "figure_b1_l1_l2",
            minimum_text_size=9.0,
        )
    )
    audit["physical_size_mm"] = [165.0, 70.0]
    return outputs, audit


def input_paths(
    config_path: Path,
    sources: Mapping[str, SourceSpec],
    b1_path: Path,
) -> list[Path]:
    paths = [config_path.resolve(), b1_path]
    for panel in PANELS:
        source = sources[panel.key]
        paths.extend((source.grid, source.metadata, *source.chains))
    return list(dict.fromkeys(paths))


def hashes(paths: Iterable[Path]) -> dict[str, str]:
    return {portable_path(path): sha256(path) for path in paths}


def validate_output_file(
    path: Path,
    *,
    expected_width_mm: float,
    expected_height_mm: float,
) -> dict[str, Any]:
    size = path.stat().st_size
    record: dict[str, Any] = {
        "path": portable_path(path),
        "sha256": sha256(path),
        "bytes": size,
    }
    if path.suffix.lower() == ".pdf":
        if size > PDF_SIZE_LIMIT:
            raise ValueError(f"PDF exceeds 2 MiB: {path} ({size} bytes)")
        record.update(
            {
                "format": "vector PDF",
                "expected_physical_size_mm": [expected_width_mm, expected_height_mm],
                "within_copernicus_size_limit": True,
            }
        )
        return record

    if path.suffix.lower() != ".png":
        raise ValueError(f"Unexpected final figure format: {path}")
    if size > RASTER_SIZE_LIMIT:
        raise ValueError(f"PNG exceeds 5 MiB: {path} ({size} bytes)")
    with Image.open(path) as image:
        dpi = image.info.get("dpi", (0.0, 0.0))
        width_px, height_px = image.size
    width_mm = width_px / float(dpi[0]) * 25.4
    height_mm = height_px / float(dpi[1]) * 25.4
    if min(float(dpi[0]), float(dpi[1])) < 599.0:
        raise ValueError(f"PNG resolution is below 600 dpi: {path}: {dpi}")
    if (
        abs(width_mm - expected_width_mm) > 0.2
        or abs(height_mm - expected_height_mm) > 0.2
    ):
        raise ValueError(
            f"PNG physical size mismatch for {path}: {width_mm:.3f} x {height_mm:.3f} mm"
        )
    record.update(
        {
            "format": "lossless PNG",
            "pixels": [width_px, height_px],
            "dpi": [float(dpi[0]), float(dpi[1])],
            "physical_size_mm": [width_mm, height_mm],
            "within_copernicus_size_limit": True,
        }
    )
    return record


def captions(b1_information: Mapping[str, Any]) -> str:
    comparison = b1_information["tau_recovery_comparison"]
    optimizer = b1_information["optimizer_status"]
    return (
        """# Final proposed captions

## USGS objective geometry and MCMC draws

**Figure X.** Relative-L1 objective geometry and retained MCMC draws for three representative two-parameter USGS-TracerLPM inversions. (a) In the DM case BISCPAS1-31__L31 ($^3$H + $^3$He(trit) + $^{14}$C), the draws occupy the short-mean-transit-time, low-dispersion end of a narrow curved valley, illustrating the trade-off between $\\tau$ and $DP$. (b) In the BMM-EPM-DM case GLACPAS1-52__L686 ($^3$H + $^{14}$C), $f_1$ is concentrated near 0.7 while $\\tau_2$ remains broadly distributed over several thousand years, illustrating weak constraint on the old-component age. (c) In the EPM case CLOWPAS1-59__L321 ($^3$H + $^{14}$C), the draws follow a strongly curved low-objective ridge in $\\tau$-$r$ space, indicating a parameter trade-off rather than two independently established optima. These panels illustrate contrasting objective geometries and are not a ranking of LPM performance.

Black points are retained target-temperature draws from pyPESTO adaptive parallel tempering. The final selected source is the adaptive parallel-tempering rescue for (a) and (b), and a targeted effective-sample-size extension of the same tempered algorithm for (c). For graphical clarity, 2,500 equally spaced rows are selected deterministically from the six concatenated final cold-chain files: 2,500 of 10,326 retained finite draws in (a), 2,500 of 10,326 in (b), and 2,500 of 67,206 in (c). The small red cross is the archived direct relative-L1 optimum, obtained with L-BFGS-B in (a) and (c), and Powell in (b). All panels use the same logarithmic L1 color scale. No objective value, optimum, or MCMC draw was recomputed.

## Figure B1

"""
        + f"""**Figure B1.** Paired absolute mean-transit-time recovery errors for the same 480 synthetic PyAges inversions optimized with relative L1 (horizontal axis) and relative L2 (vertical axis): (a) EPM and (b) DM. Each panel contains all 240 cases for that model. Points are monochrome and do not encode whether a registered parameter bound was reached. The dashed line is the 1:1 relation; points below it have a smaller mean-transit-time error with L2. Both axes are logarithmic, and no zero error requires replacement or censoring. In the RC2 paired results, L2 produced the smaller error in {comparison["l2_lower_error"]} cases, L1 in {comparison["l1_lower_error"]}, with {comparison["ties"]} ties under the registered absolute/relative tolerance rule. All 480 finite paired endpoints are shown; {optimizer["l1_reported_success"]} L1 and {optimizer["l2_reported_success"]} L2 optimizations reported success, with one finite L1 endpoint retained after an abnormal line-search termination.
"""
    )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sources",
        type=Path,
        default=DEFAULT_SOURCES,
        help="JSON file locating the archived result files",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Directory for the four final figure files",
    )
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    config_path = arguments.sources.resolve()
    output_directory = arguments.output.resolve()
    sources, b1_path = load_source_specs(config_path)
    protected = input_paths(config_path, sources, b1_path)
    before = hashes(protected)

    cases = {key: load_case(source) for key, source in sources.items()}
    usgs_outputs, usgs_information = build_usgs_figure(cases, output_directory)
    b1_frame = pd.read_csv(b1_path)
    b1_outputs, b1_information = build_b1_figure(b1_frame, output_directory)
    outputs = [*usgs_outputs, *b1_outputs]

    after = hashes(protected)
    changed = [path for path in before if before[path] != after[path]]
    if changed:
        raise RuntimeError(f"The build modified input result files: {changed}")

    quality_records = []
    for path in usgs_outputs:
        quality_records.append(
            validate_output_file(path, expected_width_mm=180.0, expected_height_mm=76.0)
        )
    for path in b1_outputs:
        quality_records.append(
            validate_output_file(path, expected_width_mm=165.0, expected_height_mm=70.0)
        )
    widths_mm = [
        record["expected_physical_size_mm"][0]
        if record["format"] == "vector PDF"
        else record["physical_size_mm"][0]
        for record in quality_records
    ]
    if min(widths_mm) < MINIMUM_WIDTH_MM:
        raise ValueError("A final figure is narrower than the 80 mm minimum")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CAPTIONS_PATH.write_text(captions(b1_information), encoding="utf-8", newline="\n")
    write_json(
        DATA_DIR / "non_regression.json",
        {
            "input_files": [str(path) for path in protected],
            "before_sha256": before,
            "after_sha256": after,
            "changed_files": changed,
            "all_inputs_unchanged": not changed,
            "simulations_executed": 0,
            "forward_model_evaluations": 0,
            "optimizations_executed": 0,
            "mcmc_executed": 0,
        },
    )
    manifest = {
        "runtime": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "matplotlib": matplotlib.__version__,
            "pillow": pillow_version,
        },
        "builder": {
            "path": portable_path(Path(__file__)),
            "sha256": sha256(Path(__file__).resolve()),
            "legacy_revision_dependency": False,
        },
        "configuration": {
            "path": portable_path(config_path),
            "sha256": sha256(config_path),
        },
        "input_sha256": before,
        "figures": {
            "usgs": usgs_information,
            "b1": b1_information,
        },
        "outputs": quality_records,
    }
    write_json(DATA_DIR / "figure_manifest.json", manifest)
    REPORT_PATH.write_text(
        f"""# Final GMD figure build

- Builder depends on historical revision scripts: **no**.
- Final figures: **2**; final files: **4** (PDF + PNG for each figure).
- PDF format: vector; PNG resolution: {PNG_DPI} dpi.
- USGS physical size: 180 x 76 mm.
- B1 physical size: 165 x 70 mm.
- Largest PDF: {max(path.stat().st_size for path in outputs if path.suffix == ".pdf")} bytes (limit {PDF_SIZE_LIMIT}).
- Largest PNG: {max(path.stat().st_size for path in outputs if path.suffix == ".png")} bytes (limit {RASTER_SIZE_LIMIT}).
- Input result files checked by SHA-256: {len(protected)}; changed: {len(changed)}.
- Simulations, forward evaluations, optimizations, and MCMC runs: **0**.
""",
        encoding="utf-8",
        newline="\n",
    )
    print(
        json.dumps(
            {
                "outputs": [str(path) for path in outputs],
                "manifest": str(DATA_DIR / "figure_manifest.json"),
                "inputs_unchanged": not changed,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
