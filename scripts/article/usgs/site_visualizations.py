# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Build aggregate, reader-facing figures for the USGS--TracerLPM study.

The figures in this module are descriptive views of the frozen public case
catalogue.  They do not execute a forward model, optimizer, or sampler.  Every
panel has a machine-readable source table and the output manifest records the
hash of each source table, figure, and this generator.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any, cast

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

SOURCE_ROWS = 1_282
GROUPED_CASES = 1_279
PREPARED_CASES = 1_138
PREPARATION_EXCLUSIONS = 141
EVALUABLE_CASES = 900
UNAVAILABLE_CASES = 238
STANDARD_MCMC_CASES = 705
HISTORICAL_COMPATIBILITY_CASES = 195
REFERENCE_COMPOSITES = 202
UNRECONCILED_ARCHIVE_TARGETS = 36

USGS_RHAT_GATE = 1.10
USGS_ESS_GATE = 100.0
STRICT_RHAT_GATE = 1.01
STRICT_ESS_GATE = 300.0

BLUE = "#0072B2"
SKY = "#56B4E9"
GREEN = "#009E73"
ORANGE = "#D55E00"
AMBER = "#E69F00"
PURPLE = "#CC79A7"
GRAY = "#6B7280"
LIGHT_GRAY = "#E5E7EB"
INK = "#172033"

DIMENSION_COLORS = {1: BLUE, 2: ORANGE, 3: GREEN, 4: PURPLE}

STAGE_ORDER = (
    "ordinary multi-chain Metropolis–Hastings",
    "adaptive parallel-tempering rescue",
    "targeted ESS extension",
    "targeted priority extension",
    "targeted recovery campaign",
    "warm-restart tempered extension",
)

STAGE_SHORT = {
    "ordinary multi-chain Metropolis–Hastings": "Ordinary MH",
    "adaptive parallel-tempering rescue": "PT rescue",
    "targeted ESS extension": "ESS extension",
    "targeted priority extension": "Priority extension",
    "targeted recovery campaign": "Recovery campaign",
    "warm-restart tempered extension": "Warm restart",
}

RECOVERY_DETAIL = (
    ("Likely recovery", 16),
    ("Pilot direct passes", 4),
    ("Accessible cases", 7),
    ("Promoted cases", 4),
    ("Hard remaining", 10),
)

DETERMINISTIC_CLASSIFICATION_EN = {
    "point publié proche du minimum commun": ("published point near a common minimum"),
    "déplacement surtout porté par la L1": "shift primarily driven by L1",
    "minima L1 et χ² distincts": "distinct L1 and chi-square minima",
    "minimum commun, déplacement modéré": ("common minimum with a moderate shift"),
    "minimum commun, déplacement important": ("common minimum with a large shift"),
    "déplacement surtout porté par le χ²": ("shift primarily driven by chi-square"),
    "dépendance modérée à la fonction objectif": (
        "moderate objective-function dependence"
    ),
}

EXCLUSION_LABEL_EN = {
    "Référence composite non rejouable": "Non-replayable composite reference",
    "Cible d'archive non auto-cohérente": ("Internally inconsistent archive target"),
}

EXCLUSION_INTERPRETATION_EN = {
    "La ligne publiée résume N>1 résultats; elle n'est pas un forward unique.": (
        "The published row summarizes more than one result and therefore does "
        "not define one forward calculation."
    ),
    (
        "Après les corrections forward, les concentrations, le χ² ou le traceur "
        "dominant archivés ne définissent pas une cible auto-cohérente."
    ): (
        "After the forward-model corrections, the archived concentrations, "
        "chi-square value, or dominant tracer do not define an internally "
        "consistent target."
    ),
}


def display_deterministic_classification(value: object) -> str:
    """Return the scientific-English display label for a frozen class."""
    text = str(value)
    return DETERMINISTIC_CLASSIFICATION_EN.get(text, text)


def display_exclusion_label(value: object) -> str:
    """Return the scientific-English display label for an exclusion class."""
    text = str(value)
    return EXCLUSION_LABEL_EN.get(text, text)


def display_exclusion_interpretation(value: object) -> str:
    """Return the scientific-English interpretation of a frozen reason."""
    text = str(value)
    return EXCLUSION_INTERPRETATION_EN.get(text, text)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _style() -> dict[Any, Any]:
    return {
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.5,
        "axes.edgecolor": "#9CA3AF",
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "axes.grid": True,
        "grid.alpha": 0.18,
        "grid.linewidth": 0.7,
        "xtick.color": INK,
        "ytick.color": INK,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "legend.frameon": False,
    }


def _panel(axis: Axes, label: str, title: str) -> None:
    axis.set_title(title, loc="left", pad=8, fontweight="semibold")
    axis.text(
        -0.10,
        1.04,
        label,
        transform=axis.transAxes,
        fontsize=11,
        fontweight="bold",
        color=INK,
        va="bottom",
    )


def _save(figure: Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.stem}.tmp{path.suffix}")
    figure.savefig(temporary, dpi=180, bbox_inches="tight")
    plt.close(figure)
    temporary.replace(path)


def _write_table(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, lineterminator="\n")


def _ecdf(values: Iterable[float]) -> tuple[np.ndarray, np.ndarray]:
    array = np.asarray(list(values), dtype=float)
    array = np.sort(array[np.isfinite(array)])
    if not len(array):
        return array, array
    return array, np.arange(1, len(array) + 1, dtype=float) / len(array)


def _positive(values: Any, floor: float = 1.0e-8) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    return np.maximum(array, floor)


def _strict_pass(mcmc: Mapping[str, Any]) -> bool:
    max_rhat = mcmc.get("max_rhat")
    min_bulk_ess = mcmc.get("min_bulk_ess")
    min_tail_ess = mcmc.get("min_tail_ess")
    if max_rhat is None or min_bulk_ess is None or min_tail_ess is None:
        return False
    return bool(
        float(max_rhat) <= STRICT_RHAT_GATE
        and float(min_bulk_ess) >= STRICT_ESS_GATE
        and float(min_tail_ess) >= STRICT_ESS_GATE
    )


def _maximum_parameter_width(record: Mapping[str, Any]) -> float:
    widths = [
        float(parameter["posterior"]["relative_half_width"])
        for parameter in record["parameters"]
        if parameter.get("posterior")
        and parameter["posterior"].get("relative_half_width") is not None
    ]
    return max(widths) if widths else math.nan


def _population_flow(data_path: Path, figure_path: Path) -> None:
    rows = [
        (
            "Table 4 rows",
            "Grouped candidate cases",
            SOURCE_ROWS,
            GROUPED_CASES,
            "grouping",
        ),
        (
            "Grouped candidate cases",
            "Prepared references",
            GROUPED_CASES,
            PREPARED_CASES,
            "eligibility",
        ),
        (
            "Grouped candidate cases",
            "Preparation exclusions",
            GROUPED_CASES,
            PREPARATION_EXCLUSIONS,
            "eligibility",
        ),
        (
            "Prepared references",
            "Individually evaluable",
            PREPARED_CASES,
            EVALUABLE_CASES,
            "target definition",
        ),
        (
            "Prepared references",
            "Unavailable targets",
            PREPARED_CASES,
            UNAVAILABLE_CASES,
            "target definition",
        ),
        (
            "Individually evaluable",
            "Standard posterior cohort",
            EVALUABLE_CASES,
            STANDARD_MCMC_CASES,
            "campaign scope",
        ),
        (
            "Individually evaluable",
            "Historical compatibility",
            EVALUABLE_CASES,
            HISTORICAL_COMPATIBILITY_CASES,
            "campaign scope",
        ),
        (
            "Unavailable targets",
            "Composite references",
            UNAVAILABLE_CASES,
            REFERENCE_COMPOSITES,
            "reason",
        ),
        (
            "Unavailable targets",
            "Unreconciled archive targets",
            UNAVAILABLE_CASES,
            UNRECONCILED_ARCHIVE_TARGETS,
            "reason",
        ),
    ]
    frame = pd.DataFrame(
        rows,
        columns=pd.Index(
            ["source", "target", "source_cases", "target_cases", "transition"]
        ),
    )
    _write_table(frame, data_path)

    nodes = {
        "Table 4 rows": (0.4, 3.2, SOURCE_ROWS, BLUE),
        "Grouped candidate cases": (2.7, 3.2, GROUPED_CASES, BLUE),
        "Prepared references": (5.0, 3.2, PREPARED_CASES, BLUE),
        "Preparation exclusions": (5.0, 1.0, PREPARATION_EXCLUSIONS, ORANGE),
        "Individually evaluable": (7.5, 3.7, EVALUABLE_CASES, BLUE),
        "Unavailable targets": (7.5, 1.8, UNAVAILABLE_CASES, PURPLE),
        "Standard posterior cohort": (10.2, 4.5, STANDARD_MCMC_CASES, GREEN),
        "Historical compatibility": (10.2, 3.0, HISTORICAL_COMPATIBILITY_CASES, AMBER),
        "Composite references": (10.2, 1.5, REFERENCE_COMPOSITES, PURPLE),
        "Unreconciled archive targets": (
            10.2,
            0.2,
            UNRECONCILED_ARCHIVE_TARGETS,
            ORANGE,
        ),
    }
    with plt.rc_context(_style()):
        figure, axis = plt.subplots(figsize=(12.2, 5.9), constrained_layout=True)
        axis.set_xlim(-0.7, 11.6)
        axis.set_ylim(-0.6, 5.5)
        axis.axis("off")
        width, height = 1.85, 0.72
        for name, (x, y, count, color) in nodes.items():
            box = FancyBboxPatch(
                (x - width / 2, y - height / 2),
                width,
                height,
                boxstyle="round,pad=0.025,rounding_size=0.08",
                facecolor="white",
                edgecolor=color,
                linewidth=2.0,
            )
            axis.add_patch(box)
            axis.text(
                x,
                y + 0.09,
                f"{count:,}",
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
                color=color,
            )
            axis.text(
                x,
                y - 0.18,
                name,
                ha="center",
                va="center",
                fontsize=8.5,
                color=INK,
                wrap=True,
            )
        for source, target, _, _, transition in rows:
            x1, y1, _, _ = nodes[source]
            x2, y2, _, target_color = nodes[target]
            start = (x1 + width / 2, y1)
            end = (x2 - width / 2, y2)
            dashed = transition == "grouping"
            arrow = FancyArrowPatch(
                start,
                end,
                arrowstyle="-|>",
                mutation_scale=11,
                linewidth=1.5,
                linestyle="--" if dashed else "-",
                color=GRAY if dashed else target_color,
                connectionstyle="arc3,rad=0.0",
            )
            axis.add_patch(arrow)
        axis.text(
            1.55,
            3.58,
            "3 rows consolidated\n(no scientific attrition)",
            ha="center",
            va="bottom",
            fontsize=8.3,
            color=GRAY,
        )
        axis.legend(
            handles=[
                Patch(
                    facecolor="white", edgecolor=BLUE, label="Main evaluated population"
                ),
                Patch(
                    facecolor="white",
                    edgecolor=GREEN,
                    label="Standard posterior cohort",
                ),
                Patch(
                    facecolor="white",
                    edgecolor=AMBER,
                    label="Historical-compatibility scope",
                ),
                Patch(
                    facecolor="white",
                    edgecolor=ORANGE,
                    label="Excluded or unreconciled",
                ),
            ],
            loc="upper left",
            ncol=2,
            fontsize=8.5,
        )
        axis.text(
            0.0,
            -0.42,
            "Counts are exact; box areas and arrow widths are not proportional to population size.",
            fontsize=8.3,
            color=GRAY,
        )
        _save(figure, figure_path)


def _composition(
    records: Sequence[Mapping[str, Any]],
    lpm_data_path: Path,
    tracer_data_path: Path,
    figure_path: Path,
) -> None:
    rows = [
        {
            "candidate_key": record["candidate_key"],
            "lpm": record["identity"]["lpm_name"],
            "tracers": record["identity"]["tracers"],
            "dimension": int(record["identity"]["n_free_parameters"]),
        }
        for record in records
    ]
    base = pd.DataFrame(rows)
    lpm = cast(
        pd.DataFrame,
        base.groupby(["lpm", "dimension"], as_index=False).size(),
    )
    lpm = lpm.rename(columns={"size": "cases"})
    tracers = cast(
        pd.DataFrame,
        base.groupby(["tracers", "dimension"], as_index=False).size(),
    )
    tracers = tracers.rename(columns={"size": "cases"})
    _write_table(lpm, lpm_data_path)
    _write_table(tracers, tracer_data_path)

    lpm_counts = cast(pd.Series, base.groupby("lpm").size())
    tracer_counts = cast(pd.Series, base.groupby("tracers").size())
    lpm_order = [str(value) for value in lpm_counts.sort_values(ascending=False).index]
    tracer_order = [
        str(value) for value in tracer_counts.sort_values(ascending=False).index
    ]
    dimensions = [1, 2, 3, 4]

    def matrix(frame: pd.DataFrame, field: str, order: list[str]) -> np.ndarray:
        pivot = frame.pivot(index=field, columns="dimension", values="cases")
        return pivot.reindex(index=order, columns=dimensions).fillna(0).to_numpy()

    def heatmap(axis: Axes, values: np.ndarray, labels: list[str]) -> None:
        axis.imshow(np.log10(values + 1), aspect="auto", cmap="Blues")
        for row_index in range(values.shape[0]):
            for column_index in range(values.shape[1]):
                value = int(values[row_index, column_index])
                if value:
                    axis.text(
                        column_index,
                        row_index,
                        str(value),
                        ha="center",
                        va="center",
                        fontsize=7.6,
                        color="white" if values[row_index, column_index] >= 40 else INK,
                        fontweight="semibold" if value >= 10 else "normal",
                    )
        axis.set_xticks(range(len(dimensions)), [f"{value}D" for value in dimensions])
        axis.set_yticks(range(len(labels)), labels)
        axis.set_xlabel("Number of free parameters")
        axis.grid(False)

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(
            1,
            2,
            figsize=(12.4, 10.2),
            constrained_layout=True,
            gridspec_kw={"width_ratios": [0.83, 1.45]},
        )
        heatmap(axes[0], matrix(lpm, "lpm", lpm_order), lpm_order)
        heatmap(axes[1], matrix(tracers, "tracers", tracer_order), tracer_order)
        _panel(axes[0], "A", "Lumped-parameter model by dimension")
        _panel(axes[1], "B", "Tracer combination by dimension")
        figure.suptitle(
            "Composition of the 900 individually evaluable inversions",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        figure.text(
            0.5,
            -0.012,
            "Cell labels are case counts; color intensity is log10(count + 1).",
            ha="center",
            fontsize=8.5,
            color=GRAY,
        )
        _save(figure, figure_path)


def _deterministic(
    records: Sequence[Mapping[str, Any]], data_path: Path, figure_path: Path
) -> None:
    rows = []
    for record in records:
        deterministic = record["deterministic"]
        identity = record["identity"]
        rows.append(
            {
                "candidate_key": record["candidate_key"],
                "dimension": int(identity["n_free_parameters"]),
                "lpm": identity["lpm_name"],
                "classification": display_deterministic_classification(
                    deterministic["classification"]
                ),
                "boundary_contact": bool(deterministic["boundary_contact"]),
                "published_relative_l1_percent": deterministic["published_l1_percent"],
                "optimized_relative_l1_percent": deterministic[
                    "l1_at_l1_optimum_percent"
                ],
                "published_to_l1_distance": deterministic["l1_distance_to_published"],
                "published_to_chi_square_distance": deterministic[
                    "chi_distance_to_published"
                ],
                "l1_to_chi_square_distance": deterministic["l1_distance_to_chi"],
            }
        )
    frame = pd.DataFrame(rows)
    frame["l1_improvement_percentage_points"] = (
        frame["published_relative_l1_percent"] - frame["optimized_relative_l1_percent"]
    )
    _write_table(frame, data_path)

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(2, 2, figsize=(12.2, 9.2), constrained_layout=True)
        axis = axes[0, 0]
        for dimension, group in frame.groupby("dimension"):
            dimension_value = int(cast(Any, dimension))
            boundary = group["boundary_contact"].to_numpy(dtype=bool)
            axis.scatter(
                _positive(group["published_to_l1_distance"].to_numpy()),
                _positive(group["published_to_chi_square_distance"].to_numpy()),
                s=np.where(boundary, 29, 17),
                facecolors=np.where(
                    boundary, "none", DIMENSION_COLORS[dimension_value]
                ),
                edgecolors=DIMENSION_COLORS[dimension_value],
                linewidths=np.where(boundary, 1.0, 0.35),
                alpha=0.63,
                label=f"{dimension_value}D (n={len(group)})",
            )
        limits = [1.0e-8, 2.0]
        axis.plot(limits, limits, linestyle="--", color=GRAY, linewidth=1.0)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlim(limits)
        axis.set_ylim(limits)
        axis.set_xlabel("Published → L1 optimum distance")
        axis.set_ylabel("Published → chi-square optimum distance")
        axis.legend(fontsize=7.8, loc="lower right")
        _panel(axis, "A", "Normalized displacement from the published point")

        axis = axes[0, 1]
        for dimension, group in frame.groupby("dimension"):
            dimension_value = int(cast(Any, dimension))
            x, y = _ecdf(group["l1_to_chi_square_distance"])
            axis.step(
                _positive(x),
                y,
                where="post",
                color=DIMENSION_COLORS[dimension_value],
                linewidth=2,
                label=f"{dimension_value}D",
            )
        axis.set_xscale("log")
        axis.set_xlabel("L1 optimum ↔ chi-square optimum distance")
        axis.set_ylabel("Cumulative fraction of cases")
        axis.set_ylim(0, 1.02)
        axis.legend(fontsize=8)
        _panel(axis, "B", "Objective-function sensitivity")

        axis = axes[1, 0]
        x, y = _ecdf(frame["l1_improvement_percentage_points"])
        axis.step(_positive(x), y, where="post", color=BLUE, linewidth=2.2)
        median = float(cast(Any, frame["l1_improvement_percentage_points"].median()))
        axis.axvline(median, color=ORANGE, linestyle="--", linewidth=1.5)
        axis.text(
            median,
            0.13,
            f" median = {median:.3g} percentage points",
            rotation=90,
            va="bottom",
            ha="right",
            fontsize=8,
            color=ORANGE,
        )
        axis.set_xscale("log")
        axis.set_xlabel("Published minus optimized relative L1 (percentage points)")
        axis.set_ylabel("Cumulative fraction of cases")
        axis.set_ylim(0, 1.02)
        _panel(axis, "C", "Improvement of the relative L1 objective")

        axis = axes[1, 1]
        contacts = (
            frame.groupby("dimension")["boundary_contact"]
            .agg(["sum", "count"])
            .reindex([1, 2, 3, 4])
            .fillna(0)
        )
        x_positions = np.arange(len(contacts))
        contact_sum = cast(pd.Series, contacts["sum"])
        contact_count = cast(pd.Series, contacts["count"])
        contact_dimensions = [int(value) for value in contacts.index]
        rates = contact_sum.to_numpy(dtype=float) / contact_count.to_numpy(dtype=float)
        bars = axis.bar(
            x_positions,
            rates * 100,
            color=[DIMENSION_COLORS[value] for value in contact_dimensions],
            alpha=0.86,
        )
        for bar, count, total in zip(bars, contact_sum, contact_count, strict=True):
            axis.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 2,
                f"{int(count)}/{int(total)}",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )
        axis.set_xticks(x_positions, [f"{value}D" for value in contact_dimensions])
        axis.set_ylabel("Cases with boundary contact (%)")
        axis.set_ylim(0, max(100, float(np.nanmax(rates * 100)) + 12))
        _panel(axis, "D", "Deterministic boundary contact")
        figure.suptitle(
            "Deterministic comparison across all 900 evaluable cases",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        figure.text(
            0.5,
            -0.012,
            "Distances are normalized by the registered parameter ranges; open circles in A denote boundary contact.",
            ha="center",
            fontsize=8.5,
            color=GRAY,
        )
        _save(figure, figure_path)


def _recovery(
    sampled: Sequence[Mapping[str, Any]], data_path: Path, figure_path: Path
) -> None:
    observed = pd.Series([record["mcmc"]["stage"] for record in sampled]).value_counts()
    missing = [stage for stage in STAGE_ORDER if stage not in observed]
    if missing:
        raise ValueError(f"Missing final MCMC stages: {missing}")
    contributions = [
        (STAGE_SHORT[stage], int(cast(Any, observed[stage]))) for stage in STAGE_ORDER
    ]
    if sum(value for _, value in contributions) != STANDARD_MCMC_CASES:
        raise ValueError("The final-stage contributions do not sum to 705 cases")
    rows = [
        {
            "scope": "final qualification stage",
            "stage": label,
            "cases": value,
            "cumulative_qualified": sum(
                count for _, count in contributions[: index + 1]
            ),
        }
        for index, (label, value) in enumerate(contributions)
    ]
    rows.extend(
        {
            "scope": "targeted recovery campaign detail",
            "stage": label,
            "cases": value,
            "cumulative_qualified": math.nan,
        }
        for label, value in RECOVERY_DETAIL
    )
    frame = pd.DataFrame(rows)
    _write_table(frame, data_path)

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(
            1,
            2,
            figsize=(12.2, 5.3),
            constrained_layout=True,
            gridspec_kw={"width_ratios": [1.65, 1.0]},
        )
        axis = axes[0]
        cumulative = np.cumsum([value for _, value in contributions])
        positions = np.arange(len(contributions))
        colors = [BLUE, SKY, GREEN, AMBER, PURPLE, ORANGE]
        bars = axis.bar(positions, [value for _, value in contributions], color=colors)
        axis.step(
            positions,
            cumulative,
            where="mid",
            color=INK,
            linewidth=2.0,
            marker="o",
            markersize=4,
            label="Cumulative qualified",
        )
        for index, (bar, addition, total) in enumerate(
            zip(bars, [value for _, value in contributions], cumulative, strict=True)
        ):
            axis.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() - 24 if index == 0 else bar.get_height() + 12,
                f"+{addition}",
                ha="center",
                fontsize=8.5,
                color="white" if index == 0 else INK,
                fontweight="semibold" if index == 0 else "normal",
            )
            axis.text(
                bar.get_x() + bar.get_width() / 2,
                total + 8 if index == 0 else total + 18,
                str(total),
                ha="center",
                fontsize=8,
                color=INK,
            )
        axis.set_xticks(
            positions, [label.replace(" ", "\n", 1) for label, _ in contributions]
        )
        axis.set_ylabel("Cases")
        axis.set_ylim(0, 780)
        axis.legend(loc="upper left", fontsize=8.5)
        _panel(axis, "A", "Incremental contribution of each final stage")

        axis = axes[1]
        labels = [label for label, _ in RECOVERY_DETAIL]
        values = [value for _, value in RECOVERY_DETAIL]
        y_positions = np.arange(len(values))
        bars = axis.barh(y_positions, values, color=PURPLE, alpha=0.82)
        axis.set_yticks(y_positions, labels)
        axis.invert_yaxis()
        axis.set_xlabel("Cases")
        axis.set_xlim(0, max(values) + 5)
        for bar, value in zip(bars, values, strict=True):
            axis.text(
                bar.get_width() + 0.4,
                bar.get_y() + bar.get_height() / 2,
                str(value),
                va="center",
                fontsize=9,
            )
        _panel(axis, "B", "Disjoint contributions within the 41-case recovery stage")
        figure.suptitle(
            "Staged recovery of all 705 standard posterior cases",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        _save(figure, figure_path)


def _diagnostic_frame(sampled: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    rows = []
    for record in sampled:
        mcmc = record["mcmc"]
        rows.append(
            {
                "candidate_key": record["candidate_key"],
                "dimension": int(record["identity"]["n_free_parameters"]),
                "stage": mcmc["stage"],
                "stage_short": STAGE_SHORT.get(mcmc["stage"], mcmc["stage"]),
                "max_rhat": mcmc["max_rhat"],
                "min_bulk_ess": mcmc["min_bulk_ess"],
                "min_tail_ess": mcmc["min_tail_ess"],
                "passes_usgs_gate": bool(
                    float(mcmc["max_rhat"]) <= USGS_RHAT_GATE
                    and float(mcmc["min_bulk_ess"]) >= USGS_ESS_GATE
                    and float(mcmc["min_tail_ess"]) >= USGS_ESS_GATE
                ),
                "passes_strict_diagnostic": _strict_pass(mcmc),
            }
        )
    return pd.DataFrame(rows)


def _diagnostics(frame: pd.DataFrame, data_path: Path, figure_path: Path) -> None:
    _write_table(frame, data_path)
    with plt.rc_context(_style()):
        figure, axes = plt.subplots(2, 2, figsize=(12.2, 9.0), constrained_layout=True)
        axis = axes[0, 0]
        x, y = _ecdf(frame["max_rhat"])
        axis.step(x, y, where="post", color=BLUE, linewidth=2.1)
        axis.axvline(
            STRICT_RHAT_GATE, color=ORANGE, linestyle="--", label="Strict 1.01"
        )
        axis.axvline(
            USGS_RHAT_GATE, color=GREEN, linestyle=":", linewidth=2, label="USGS 1.10"
        )
        axis.set_xlabel("Maximum split rank-normalized folded R-hat")
        axis.set_ylabel("Cumulative fraction of cases")
        axis.set_ylim(0, 1.02)
        axis.legend(fontsize=8)
        _panel(axis, "A", "R-hat distribution and both gates")

        axis = axes[0, 1]
        for column, color, label in (
            ("min_bulk_ess", BLUE, "Minimum bulk ESS"),
            ("min_tail_ess", PURPLE, "Minimum tail ESS"),
        ):
            x, y = _ecdf(frame[column])
            axis.step(x, y, where="post", color=color, linewidth=2, label=label)
        axis.axvline(
            USGS_ESS_GATE, color=GREEN, linestyle=":", linewidth=2, label="USGS 100"
        )
        axis.axvline(STRICT_ESS_GATE, color=ORANGE, linestyle="--", label="Strict 300")
        axis.set_xscale("log")
        axis.set_xlabel("Effective sample size")
        axis.set_ylabel("Cumulative fraction of cases")
        axis.set_ylim(0, 1.02)
        axis.legend(fontsize=8)
        _panel(axis, "B", "Bulk and tail ESS distributions")

        axis = axes[1, 0]
        dimension = frame.groupby("dimension")["passes_strict_diagnostic"].agg(
            ["sum", "count"]
        )
        rates = dimension["sum"] / dimension["count"] * 100
        bars = axis.bar(
            np.arange(len(dimension)),
            rates,
            color=[DIMENSION_COLORS[value] for value in dimension.index],
        )
        for bar, passed, total in zip(
            bars, dimension["sum"], dimension["count"], strict=True
        ):
            axis.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 2,
                f"{int(passed)}/{int(total)}",
                ha="center",
                fontsize=8.5,
            )
        axis.set_xticks(
            np.arange(len(dimension)), [f"{value}D" for value in dimension.index]
        )
        axis.set_ylabel("Cases meeting 1.01/300/300 (%)")
        axis.set_ylim(0, 108)
        _panel(axis, "C", "Secondary strict diagnostic by dimension")

        axis = axes[1, 1]
        stage = frame.groupby("stage_short")["passes_strict_diagnostic"].agg(
            ["sum", "count"]
        )
        order = [STAGE_SHORT[value] for value in STAGE_ORDER]
        stage = stage.reindex(order)
        rates = stage["sum"] / stage["count"] * 100
        y_positions = np.arange(len(stage))
        bars = axis.barh(y_positions, rates, color=SKY)
        axis.set_yticks(y_positions, stage.index)
        axis.invert_yaxis()
        axis.set_xlabel("Cases meeting 1.01/300/300 (%)")
        axis.set_xlim(0, 108)
        for bar, passed, total in zip(bars, stage["sum"], stage["count"], strict=True):
            axis.text(
                min(bar.get_width() + 1.5, 101),
                bar.get_y() + bar.get_height() / 2,
                f"{int(passed)}/{int(total)}",
                va="center",
                fontsize=8,
            )
        _panel(axis, "D", "Secondary strict diagnostic by final stage")
        strict_total = int(cast(Any, frame["passes_strict_diagnostic"].sum()))
        figure.suptitle(
            f"Final diagnostics: 705/705 pass USGS gates; {strict_total}/705 pass 1.01/300/300",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        _save(figure, figure_path)


def _identifiability(
    sampled: Sequence[Mapping[str, Any]],
    diagnostics: pd.DataFrame,
    data_path: Path,
    figure_path: Path,
) -> None:
    rows = []
    strict_by_key = diagnostics.set_index("candidate_key")[
        "passes_strict_diagnostic"
    ].to_dict()
    for record in sampled:
        mcmc = record["mcmc"]
        maximum_width = _maximum_parameter_width(record)
        correlation = mcmc["max_abs_parameter_correlation"]
        broad_or_correlated = bool(
            maximum_width > 0.5
            or (correlation is not None and float(correlation) > 0.9)
            or bool(mcmc["boundary_contact"])
        )
        rows.append(
            {
                "candidate_key": record["candidate_key"],
                "dimension": int(record["identity"]["n_free_parameters"]),
                "stage": mcmc["stage"],
                "stage_short": STAGE_SHORT.get(mcmc["stage"], mcmc["stage"]),
                "minimum_relative_l1_percent": mcmc["minimum_relative_l1_percent"],
                "maximum_parameter_relative_half_width_75": maximum_width,
                "maximum_absolute_parameter_correlation": correlation,
                "posterior_boundary_contact": bool(mcmc["boundary_contact"]),
                "passes_strict_diagnostic": bool(
                    strict_by_key[record["candidate_key"]]
                ),
                "broad_correlated_or_boundary": broad_or_correlated,
            }
        )
    frame = pd.DataFrame(rows)
    _write_table(frame, data_path)

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(2, 2, figsize=(12.2, 9.3), constrained_layout=True)
        axis = axes[0, 0]
        for dimension, group in frame.groupby("dimension"):
            dimension_value = int(cast(Any, dimension))
            axis.scatter(
                _positive(group["minimum_relative_l1_percent"]),
                _positive(group["maximum_parameter_relative_half_width_75"]),
                s=18,
                color=DIMENSION_COLORS[dimension_value],
                alpha=0.55,
                label=f"{dimension_value}D",
            )
        axis.axhline(
            0.5,
            color=ORANGE,
            linestyle="--",
            linewidth=1.2,
            label="Broadness guide 0.5",
        )
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlabel("Best retained relative L1 (%)")
        axis.set_ylabel("Maximum parameter relative 75% half-width")
        axis.legend(fontsize=7.8)
        _panel(axis, "A", "Fit level versus parameter uncertainty")

        axis = axes[0, 1]
        available = frame.dropna(subset=["maximum_absolute_parameter_correlation"])
        for dimension, group in available.groupby("dimension"):
            dimension_value = int(cast(Any, dimension))
            axis.scatter(
                _positive(group["maximum_parameter_relative_half_width_75"]),
                group["maximum_absolute_parameter_correlation"],
                s=22,
                color=DIMENSION_COLORS[dimension_value],
                alpha=0.58,
                label=f"{dimension_value}D",
            )
        axis.axvline(0.5, color=ORANGE, linestyle="--", linewidth=1.2)
        axis.axhline(0.9, color=PURPLE, linestyle=":", linewidth=1.5)
        axis.set_xscale("log")
        axis.set_xlabel("Maximum parameter relative 75% half-width")
        axis.set_ylabel("Maximum absolute parameter correlation")
        axis.set_ylim(0, 1.02)
        _panel(axis, "B", "Width and correlation identify different ambiguities")

        axis = axes[1, 0]
        stage_order = [STAGE_SHORT[value] for value in STAGE_ORDER]
        matrix = pd.crosstab(frame["stage_short"], frame["dimension"]).reindex(
            index=stage_order, columns=[1, 2, 3], fill_value=0
        )
        values = matrix.to_numpy()
        axis.imshow(np.log10(values + 1), aspect="auto", cmap="Blues")
        for row_index in range(values.shape[0]):
            for column_index in range(values.shape[1]):
                axis.text(
                    column_index,
                    row_index,
                    str(int(values[row_index, column_index])),
                    ha="center",
                    va="center",
                    color="white" if values[row_index, column_index] >= 40 else INK,
                    fontsize=8.5,
                )
        axis.set_xticks(range(3), ["1D", "2D", "3D"])
        axis.set_yticks(range(len(matrix.index)), matrix.index)
        axis.grid(False)
        axis.set_xlabel("Number of free parameters")
        _panel(axis, "C", "Final stage as a practical difficulty indicator")

        axis = axes[1, 1]
        summary = pd.crosstab(
            frame["passes_strict_diagnostic"],
            frame["broad_correlated_or_boundary"],
        ).reindex(index=[True, False], columns=[False, True], fill_value=0)
        values = summary.to_numpy()
        axis.imshow(values, cmap="Purples")
        for row_index in range(2):
            for column_index in range(2):
                axis.text(
                    column_index,
                    row_index,
                    str(int(values[row_index, column_index])),
                    ha="center",
                    va="center",
                    fontsize=18,
                    fontweight="semibold",
                    color=(
                        "white"
                        if values[row_index, column_index] > values.max() / 2
                        else INK
                    ),
                )
        axis.set_xticks([0, 1], ["No warning", "Broad, correlated,\nor boundary"])
        axis.set_yticks(
            [0, 1], ["Passes strict\ndiagnostic", "Does not pass\nstrict diagnostic"]
        )
        axis.grid(False)
        _panel(axis, "D", "Sampling strictness is separate from identifiability")
        figure.suptitle(
            "Convergence, fit, and identifiability across 705 qualified posteriors",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        figure.text(
            0.5,
            -0.012,
            "Panel D flags width > 0.5, |correlation| > 0.9, or posterior boundary contact; it is descriptive, not a qualification rule.",
            ha="center",
            fontsize=8.4,
            color=GRAY,
        )
        _save(figure, figure_path)


def _uncertainty(
    sampled: Sequence[Mapping[str, Any]], data_path: Path, figure_path: Path
) -> None:
    rows = []
    for record in sampled:
        common = {
            "candidate_key": record["candidate_key"],
            "dimension": int(record["identity"]["n_free_parameters"]),
        }
        for parameter in record["parameters"]:
            posterior = parameter.get("posterior")
            if not posterior or posterior.get("relative_half_width") is None:
                continue
            rows.append(
                {
                    **common,
                    "scope": "individual parameter",
                    "metric": parameter["name"],
                    "relative_half_width_75": posterior["relative_half_width"],
                }
            )
        for metric, posterior in record["mcmc"]["derived"].items():
            if posterior.get("relative_half_width") is None:
                continue
            rows.append(
                {
                    **common,
                    "scope": "derived RTD metric",
                    "metric": metric,
                    "relative_half_width_75": posterior["relative_half_width"],
                }
            )
    frame = pd.DataFrame(rows)
    _write_table(frame, data_path)
    individual = frame.loc[frame["scope"].eq("individual parameter")]
    derived = frame.loc[frame["scope"].eq("derived RTD metric")]
    per_case_individual = individual.groupby("candidate_key")[
        "relative_half_width_75"
    ].max()
    per_case_derived = derived.pivot_table(
        index="candidate_key", columns="metric", values="relative_half_width_75"
    )

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(2, 2, figsize=(12.2, 9.2), constrained_layout=True)
        axis = axes[0, 0]
        groups = [
            (individual["relative_half_width_75"], BLUE, "Individual parameters"),
            (
                derived.loc[
                    derived["metric"].isin(["mean", "std"]), "relative_half_width_75"
                ],
                ORANGE,
                "Derived mean and standard deviation",
            ),
            (
                derived.loc[
                    derived["metric"].str.startswith("p"), "relative_half_width_75"
                ],
                GREEN,
                "Derived RTD quantiles",
            ),
        ]
        for values, color, label in groups:
            x, y = _ecdf(values)
            axis.step(
                _positive(x), y, where="post", color=color, linewidth=2, label=label
            )
        axis.set_xscale("log")
        axis.set_xlabel("Relative 75% half-width")
        axis.set_ylabel("Cumulative fraction of intervals")
        axis.set_ylim(0, 1.02)
        axis.legend(fontsize=7.8)
        _panel(axis, "A", "All reported interval widths")

        axis = axes[0, 1]
        metrics = ["mean", "std", "p10", "p25", "p50", "p75", "p90"]
        values = [
            _positive(
                derived.loc[derived["metric"].eq(metric), "relative_half_width_75"]
            )
            for metric in metrics
        ]
        box = axis.boxplot(values, patch_artist=True, showfliers=False)
        for patch, color in zip(
            box["boxes"], [BLUE, ORANGE, GREEN, GREEN, GREEN, GREEN, GREEN], strict=True
        ):
            patch.set_facecolor(color)
            patch.set_alpha(0.58)
        axis.set_yscale("log")
        axis.set_xticks(range(1, len(metrics) + 1), metrics)
        axis.set_ylabel("Relative 75% half-width")
        _panel(axis, "B", "Uncertainty by derived RTD metric")

        axis = axes[1, 0]
        paired = pd.concat(
            [per_case_individual.rename("individual"), per_case_derived["mean"]],
            axis=1,
        ).dropna()
        axis.scatter(
            _positive(paired["individual"]),
            _positive(paired["mean"]),
            color=BLUE,
            alpha=0.5,
            s=18,
        )
        lower = min(axis.get_xlim()[0], axis.get_ylim()[0], 1.0e-4)
        upper = max(axis.get_xlim()[1], axis.get_ylim()[1])
        axis.plot([lower, upper], [lower, upper], linestyle="--", color=GRAY)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlabel("Largest individual-parameter relative half-width")
        axis.set_ylabel("Derived mean relative half-width")
        _panel(axis, "C", "Derived mean versus the least precise parameter")

        axis = axes[1, 1]
        quantile_metrics = ["p10", "p25", "p50", "p75", "p90"]
        maximum_quantile = per_case_derived[quantile_metrics].max(axis=1)
        paired = pd.concat(
            [
                per_case_individual.rename("individual"),
                maximum_quantile.rename("quantile"),
            ],
            axis=1,
        ).dropna()
        axis.scatter(
            _positive(paired["individual"]),
            _positive(paired["quantile"]),
            color=GREEN,
            alpha=0.5,
            s=18,
        )
        lower = min(axis.get_xlim()[0], axis.get_ylim()[0], 1.0e-4)
        upper = max(axis.get_xlim()[1], axis.get_ylim()[1])
        axis.plot([lower, upper], [lower, upper], linestyle="--", color=GRAY)
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlabel("Largest individual-parameter relative half-width")
        axis.set_ylabel("Largest derived-quantile relative half-width")
        _panel(axis, "D", "Derived quantiles versus the least precise parameter")
        figure.suptitle(
            "Individual-parameter and derived RTD uncertainty",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        figure.text(
            0.5,
            -0.012,
            "Relative widths become unstable when a median is near zero; the complete absolute intervals remain in the JSON Lines catalogue.",
            ha="center",
            fontsize=8.4,
            color=GRAY,
        )
        _save(figure, figure_path)


def _effort(
    sampled: Sequence[Mapping[str, Any]], data_path: Path, figure_path: Path
) -> None:
    rows = []
    for record in sampled:
        mcmc = record["mcmc"]
        rows.append(
            {
                "candidate_key": record["candidate_key"],
                "dimension": int(record["identity"]["n_free_parameters"]),
                "stage": mcmc["stage"],
                "stage_short": STAGE_SHORT.get(mcmc["stage"], mcmc["stage"]),
                "algorithm": mcmc["algorithm"],
                "samples_per_ensemble": mcmc["samples_per_ensemble"],
                "retained_draws": mcmc["retained_draws"],
            }
        )
    frame = pd.DataFrame(rows)
    _write_table(frame, data_path)

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(1, 2, figsize=(12.2, 5.2), constrained_layout=True)
        axis = axes[0]
        for dimension, group in frame.groupby("dimension"):
            dimension_value = int(cast(Any, dimension))
            axis.scatter(
                group["samples_per_ensemble"],
                group["retained_draws"],
                color=DIMENSION_COLORS[dimension_value],
                alpha=0.52,
                s=19,
                label=f"{dimension_value}D",
            )
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlim(2_500, 100_000)
        axis.set_xticks(
            [3_000, 10_000, 30_000, 100_000],
            ["3,000", "10,000", "30,000", "100,000"],
        )
        axis.set_xlabel("Recorded samples per ensemble")
        axis.set_ylabel("Final retained draws")
        axis.legend(fontsize=8)
        _panel(axis, "A", "Recorded sampling counts by dimension")

        axis = axes[1]
        order = [STAGE_SHORT[value] for value in STAGE_ORDER]
        values = [
            _positive(frame.loc[frame["stage_short"].eq(stage), "samples_per_ensemble"])
            for stage in order
        ]
        box = axis.boxplot(values, vert=False, patch_artist=True, showfliers=False)
        colors = [BLUE, SKY, GREEN, AMBER, PURPLE, ORANGE]
        for patch, color in zip(box["boxes"], colors, strict=True):
            patch.set_facecolor(color)
            patch.set_alpha(0.65)
        axis.set_xscale("log")
        axis.set_xlim(2_500, 100_000)
        axis.set_xticks(
            [3_000, 10_000, 30_000, 100_000],
            ["3,000", "10,000", "30,000", "100,000"],
        )
        axis.set_yticks(range(1, len(order) + 1), order)
        axis.set_xlabel("Recorded samples per ensemble")
        _panel(axis, "B", "Sampling-count proxy by final stage")
        figure.suptitle(
            "Recorded computational effort proxies for the final chain sets",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        figure.text(
            0.5,
            -0.02,
            "These counts are not wall-clock benchmarks: algorithms, temperatures, restarts, hardware, and retained fractions differ between stages.",
            ha="center",
            fontsize=8.5,
            color=GRAY,
        )
        _save(figure, figure_path)


def _exclusions(unavailable: pd.DataFrame, data_path: Path, figure_path: Path) -> None:
    translated = unavailable.copy()
    translated["reason"] = translated["causal_label"].map(display_exclusion_label)
    aggregate_rows: list[dict[str, Any]] = [
        {
            "panel": "preparation",
            "category": "Prepared reference calculations",
            "reason": "Eligible after preparation",
            "cases": PREPARED_CASES,
        },
        {
            "panel": "preparation",
            "category": "Blocked before preparation",
            "reason": "Published BMM helium-4 output semantics unresolved",
            "cases": PREPARATION_EXCLUSIONS,
        },
    ]
    for panel, field in (
        ("lpm", "lpm_name"),
        ("fit_type", "fit_type"),
        ("failing_tracers", "failing_tracers"),
    ):
        grouped = translated.groupby([field, "reason"], dropna=False).size()
        for group_key, cases in grouped.items():
            category, reason = cast(tuple[Any, Any], group_key)
            aggregate_rows.append(
                {
                    "panel": panel,
                    "category": "Missing" if pd.isna(category) else str(category),
                    "reason": reason,
                    "cases": int(cast(Any, cases)),
                }
            )
    reason_counts = translated.groupby("reason").size()
    for reason, cases in reason_counts.items():
        aggregate_rows.append(
            {
                "panel": "reason",
                "category": reason,
                "reason": reason,
                "cases": int(cast(Any, cases)),
            }
        )
    aggregate = pd.DataFrame(aggregate_rows)
    _write_table(aggregate, data_path)

    reasons = [str(value) for value in reason_counts.index]
    reason_colors = {
        reason: PURPLE if reason.startswith("Non-replayable") else ORANGE
        for reason in reasons
    }
    reason_short = {
        reason: (
            "Composite reference"
            if reason.startswith("Non-replayable")
            else "Unreconciled archive target"
        )
        for reason in reasons
    }

    def stacked(axis: Axes, field: str, top: int | None = None) -> None:
        table = pd.crosstab(translated[field], translated["reason"])
        if top is not None:
            table = table.loc[
                table.sum(axis=1).sort_values(ascending=False).head(top).index
            ]
        else:
            table = table.loc[table.sum(axis=1).sort_values(ascending=False).index]
        positions = np.arange(len(table))
        left = np.zeros(len(table))
        for reason in reasons:
            values = table.get(reason, pd.Series(0, index=table.index)).to_numpy()
            bars = axis.barh(
                positions,
                values,
                left=left,
                color=reason_colors[reason],
                label=reason_short[reason],
            )
            for bar, value, offset in zip(bars, values, left, strict=True):
                if value >= 5:
                    axis.text(
                        offset + value / 2,
                        bar.get_y() + bar.get_height() / 2,
                        str(int(value)),
                        ha="center",
                        va="center",
                        fontsize=7.8,
                        color="white" if value >= 12 else INK,
                    )
            left += values
        axis.set_yticks(positions, table.index)
        axis.invert_yaxis()
        axis.set_xlabel("Cases")

    with plt.rc_context(_style()):
        figure, axes = plt.subplots(2, 2, figsize=(12.2, 9.4), constrained_layout=True)
        axis = axes[0, 0]
        bars = axis.bar(
            [0, 1],
            [PREPARED_CASES, PREPARATION_EXCLUSIONS],
            color=[BLUE, ORANGE],
        )
        axis.set_xticks([0, 1], ["Prepared\nreferences", "Blocked before\npreparation"])
        axis.set_ylabel("Candidate cases")
        for bar, value in zip(
            bars, [PREPARED_CASES, PREPARATION_EXCLUSIONS], strict=True
        ):
            axis.text(
                bar.get_x() + bar.get_width() / 2, value + 25, str(value), ha="center"
            )
        axis.set_ylim(0, 1_260)
        _panel(axis, "A", "Preparation outcome from 1,279 grouped candidates")

        axis = axes[0, 1]
        stacked(axis, "fit_type")
        _panel(axis, "B", "Unavailable targets by published fit type")

        stacked(axes[1, 0], "lpm_name")
        _panel(axes[1, 0], "C", "Unavailable targets by model family")

        stacked(axes[1, 1], "failing_tracers", top=10)
        _panel(axes[1, 1], "D", "Most frequent failing-tracer sets")
        handles = [
            Patch(color=reason_colors[value], label=reason_short[value])
            for value in reasons
        ]
        figure.legend(
            handles=handles,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.005),
            ncol=2,
            fontsize=8.3,
        )
        figure.suptitle(
            "Eligibility boundaries and the documented unavailable-target ledger",
            fontsize=13,
            fontweight="semibold",
            color=INK,
        )
        figure.text(
            0.5,
            -0.035,
            "The two unavailable-target reasons total 202 composite references and 36 internally inconsistent archive targets.",
            ha="center",
            fontsize=8.4,
            color=GRAY,
        )
        _save(figure, figure_path)


def build_site_visualizations(
    *,
    records: Sequence[Mapping[str, Any]],
    unavailable: pd.DataFrame,
    output: Path,
    generated_on: str,
) -> dict[str, Any]:
    """Generate every aggregate figure, source table, and provenance manifest."""
    if len(records) != EVALUABLE_CASES:
        raise ValueError(f"Expected 900 records, found {len(records)}")
    sampled = [record for record in records if record["mcmc"]["qualified"] is not None]
    if len(sampled) != STANDARD_MCMC_CASES:
        raise ValueError(f"Expected 705 sampled records, found {len(sampled)}")
    if len(unavailable) != UNAVAILABLE_CASES:
        raise ValueError(f"Expected 238 unavailable records, found {len(unavailable)}")

    figure_root = output / "figures" / "summary"
    data_root = output / "data" / "visualizations"
    figure_root.mkdir(parents=True, exist_ok=True)
    data_root.mkdir(parents=True, exist_ok=True)

    artifacts: list[tuple[str, list[str]]] = []

    def paths(stem: str, sources: Sequence[str]) -> tuple[list[Path], Path]:
        source_paths = [data_root / name for name in sources]
        figure_path = figure_root / f"{stem}.png"
        artifacts.append((figure_path.name, [path.name for path in source_paths]))
        return source_paths, figure_path

    source, figure = paths("population_flow", ["population_flow.csv"])
    _population_flow(source[0], figure)

    source, figure = paths(
        "population_composition",
        ["population_composition_lpm.csv", "population_composition_tracers.csv"],
    )
    _composition(records, source[0], source[1], figure)

    source, figure = paths("deterministic_comparison", ["deterministic_comparison.csv"])
    _deterministic(records, source[0], figure)

    source, figure = paths("mcmc_recovery", ["mcmc_recovery.csv"])
    _recovery(sampled, source[0], figure)

    diagnostics = _diagnostic_frame(sampled)
    source, figure = paths("mcmc_diagnostics", ["mcmc_diagnostics.csv"])
    _diagnostics(diagnostics, source[0], figure)

    source, figure = paths(
        "posterior_identifiability", ["posterior_identifiability.csv"]
    )
    _identifiability(sampled, diagnostics, source[0], figure)

    source, figure = paths("posterior_uncertainty", ["posterior_uncertainty.csv"])
    _uncertainty(sampled, source[0], figure)

    source, figure = paths("sampling_effort", ["sampling_effort.csv"])
    _effort(sampled, source[0], figure)

    source, figure = paths("exclusions", ["exclusions.csv"])
    _exclusions(unavailable, source[0], figure)

    script_path = Path(__file__).resolve()
    repository_root = script_path.parents[3]
    generator_paths = (
        script_path,
        repository_root / "scripts" / "article" / "usgs" / "build_case_catalog.py",
        repository_root
        / "scripts"
        / "qualification"
        / "reconstruct_usgs_objective_surfaces.py",
        repository_root
        / "scripts"
        / "qualification"
        / "reconstruct_usgs_dimension_examples.py",
    )
    representative_assets = sorted(
        path
        for path in (output / "figures").rglob("*")
        if path.is_file()
        and "summary" not in path.relative_to(output / "figures").parts
        and path.suffix.lower() in {".png", ".json"}
    )
    manifest = {
        "schema_version": 1,
        "generated_on": generated_on,
        "generator": {
            "path": "scripts/article/usgs/site_visualizations.py",
            "sha256": _sha256(script_path),
        },
        "generators": [
            {
                "path": path.relative_to(repository_root).as_posix(),
                "sha256": _sha256(path),
            }
            for path in generator_paths
        ],
        "catalogue_inputs": {
            name: _sha256(output / "data" / name)
            for name in (
                "case_catalog.jsonl",
                "unavailable_cases_238.csv",
                "catalog_metadata.json",
            )
            if (output / "data" / name).is_file()
        },
        "figures": [
            {
                "path": f"figures/summary/{figure_name}",
                "sha256": _sha256(figure_root / figure_name),
                "source_tables": [
                    {
                        "path": f"data/visualizations/{source_name}",
                        "sha256": _sha256(data_root / source_name),
                    }
                    for source_name in source_names
                ],
            }
            for figure_name, source_names in artifacts
        ],
        "representative_assets": [
            {
                "path": path.relative_to(output).as_posix(),
                "sha256": _sha256(path),
            }
            for path in representative_assets
        ],
    }
    manifest_path = output / "data" / "visualization_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return manifest
