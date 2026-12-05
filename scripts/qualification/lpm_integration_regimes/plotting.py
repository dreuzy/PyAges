# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Publication figures for the integration-regime qualification."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.typing import ColorType

from scripts.common.publication_plotting import PUBLICATION_RC, mm_to_in, save_pdf_png

from .config import ExperimentConfig


def _model_colors(models: list[str]) -> dict[str, ColorType]:
    palette = plt.get_cmap("tab20")
    return {model: palette(index % 20) for index, model in enumerate(models)}


def plot_resolution_map(
    requirements: pd.DataFrame,
    case_table: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot required regular-grid size against distribution width."""

    target = min(config.target_relative_errors)
    frame = requirements.loc[requirements["target_relative_error"] == target].merge(
        case_table[["case_id", "central_90_width_years"]],
        on="case_id",
        validate="one_to_one",
    )
    models = sorted(frame["model"].unique())
    colors = _model_colors(models)
    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(figsize=(mm_to_in(180), mm_to_in(108)))
        for model in models:
            selected = frame.loc[frame["model"] == model]
            tested = selected["status"] == "tested"
            axis.scatter(
                selected.loc[tested, "central_90_width_years"],
                selected.loc[tested, "required_intervals"],
                color=colors[model],
                s=30,
                label=model,
            )
            axis.scatter(
                selected.loc[~tested, "central_90_width_years"],
                selected.loc[~tested, "tested_interval_lower_bound"],
                facecolors="none",
                edgecolors=colors[model],
                marker="^",
                s=42,
            )
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlabel("Central 90% width (years)")
        axis.set_ylabel("Required fixed-grid intervals")
        axis.set_title(f"Worst-phase requirement at {100 * target:g}% relative error")
        axis.grid(True, which="both", alpha=0.25)
        axis.legend(
            ncol=4,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.17),
            frameon=False,
        )
        figure.text(
            0.5,
            0.015,
            "Open triangles: target not reached; value is a tested lower bound.",
            ha="center",
            va="bottom",
        )
        figure.tight_layout(rect=(0.0, 0.18, 1.0, 1.0))
        save_pdf_png(
            figure,
            output,
            "figure1_distribution_width_and_grid_requirement",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


def plot_speed_regimes(
    gains: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Plot repeated-cost ratios for fixed-grid and adaptive alternatives."""

    target = min(config.target_relative_errors)
    frame = gains.loc[gains["target_relative_error"] == target]
    models = sorted(frame["model"].unique())
    colors = _model_colors(models)
    with plt.rc_context(PUBLICATION_RC):
        figure, axes = plt.subplots(
            1,
            2,
            figsize=(mm_to_in(180), mm_to_in(110)),
            sharex=True,
        )
        definitions = (
            (
                "fixed_grid_to_pyages_time_ratio",
                "Fixed midpoint grid / PyAges",
                (config.large_gain_ratio, config.very_large_gain_ratio),
            ),
            (
                "adaptive_to_pyages_time_ratio",
                "Adaptive quadrature / PyAges",
                (config.adaptive_significant_ratio,),
            ),
        )
        for axis, (column, title, thresholds) in zip(axes, definitions, strict=True):
            for model in models:
                selected = frame.loc[frame["model"] == model]
                if column == "fixed_grid_to_pyages_time_ratio":
                    tested = selected["resolution_status"] == "tested"
                    axis.scatter(
                        selected.loc[tested, "window_to_central_90_width_ratio"],
                        selected.loc[tested, column],
                        color=colors[model],
                        s=28,
                        label=model,
                    )
                    axis.scatter(
                        selected.loc[~tested, "window_to_central_90_width_ratio"],
                        selected.loc[~tested, column],
                        facecolors="none",
                        edgecolors=colors[model],
                        marker="^",
                        s=42,
                    )
                else:
                    axis.scatter(
                        selected["window_to_central_90_width_ratio"],
                        selected[column],
                        color=colors[model],
                        s=28,
                        label=model,
                    )
            for threshold in thresholds:
                axis.axhline(threshold, color="0.35", linestyle="--", linewidth=0.9)
            axis.set_xscale("log")
            axis.set_yscale("log")
            axis.set_title(title)
            axis.set_xlabel("Tracer window / central 90% width")
            axis.grid(True, which="both", alpha=0.25)
        axes[0].set_ylabel("Repeated-evaluation time ratio")
        handles, labels = axes[1].get_legend_handles_labels()
        figure.legend(
            handles,
            labels,
            ncol=4,
            loc="lower center",
            bbox_to_anchor=(0.5, 0.035),
            frameon=False,
        )
        figure.suptitle(f"Cost ratios at {100 * target:g}% fixed-grid target")
        figure.text(
            0.5,
            0.012,
            "Open triangles: fixed-grid target not reached (measured lower bound).",
            ha="center",
        )
        figure.tight_layout(rect=(0.0, 0.24, 1.0, 0.95))
        save_pdf_png(
            figure,
            output,
            "figure2_repeated_cost_regimes",
            dpi=config.figure_dpi,
        )
        plt.close(figure)


def plot_gain_by_model(
    gains: pd.DataFrame,
    output: Path,
    config: ExperimentConfig,
) -> None:
    """Summarize within-family ranges without hiding parameter dependence."""

    target = min(config.target_relative_errors)
    frame = gains.loc[gains["target_relative_error"] == target].copy()
    order = (
        frame.groupby("model")["fixed_grid_to_pyages_time_ratio"]
        .median()
        .sort_values()
        .index.tolist()
    )
    with plt.rc_context(PUBLICATION_RC):
        figure, axis = plt.subplots(figsize=(mm_to_in(150), mm_to_in(100)))
        for position, model in enumerate(order):
            selected = frame.loc[frame["model"] == model]
            values = selected["fixed_grid_to_pyages_time_ratio"].to_numpy(dtype=float)
            tested = selected["resolution_status"] == "tested"
            axis.scatter(
                selected.loc[tested, "fixed_grid_to_pyages_time_ratio"],
                np.full(int(tested.sum()), position),
                color="#2b6f9c",
                s=28,
            )
            axis.scatter(
                selected.loc[~tested, "fixed_grid_to_pyages_time_ratio"],
                np.full(int((~tested).sum()), position),
                facecolors="none",
                edgecolors="#2b6f9c",
                marker="^",
                s=42,
            )
            axis.plot(
                [np.min(values), np.max(values)],
                [position, position],
                color="#2b6f9c",
                linewidth=1.2,
                zorder=0,
            )
        axis.axvline(config.large_gain_ratio, color="0.35", linestyle="--")
        axis.axvline(config.very_large_gain_ratio, color="0.35", linestyle=":")
        axis.set_xscale("log")
        axis.set_yticks(np.arange(len(order)), order)
        axis.set_xlabel("Fixed-grid / PyAges repeated-evaluation time ratio")
        axis.set_title(
            f"Parameter dependence within each family ({100 * target:g}% target)"
        )
        axis.grid(True, axis="x", which="both", alpha=0.25)
        figure.text(
            0.5,
            0.01,
            "Open triangles: fixed-grid target not reached (measured lower bound).",
            ha="center",
        )
        figure.tight_layout(rect=(0.0, 0.06, 1.0, 1.0))
        save_pdf_png(
            figure,
            output,
            "figure3_gain_range_by_distribution",
            dpi=config.figure_dpi,
        )
        plt.close(figure)
