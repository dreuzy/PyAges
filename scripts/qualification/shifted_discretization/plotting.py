# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Publication-size figures derived from benchmark result tables.

Plot functions consume the machine-readable tables produced by :mod:`cases`
and :mod:`timing`; they do not recompute numerical experiments.  Every figure
is written in both vector PDF and high-resolution PNG form using the shared
publication style.  Method labels, colors, scale ticks, panel dimensions, and
file names are centralized here so composite and standalone panels remain
consistent.

The caller must create ``output`` before invoking these functions.  The
configured DPI affects PNG files only.  Figures display relative errors as
fractions or percentages according to their axis labels; source CSV values are
never rescaled in place.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg", force=True)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402

from scripts.common.publication_plotting import (
    PUBLICATION_RC,
    mm_to_in,
    save_pdf_png,
)

from .config import ExperimentConfig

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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            ylabel="Maximum absolute relative error (%)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            ylabel="Maximum absolute relative error (%)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            ylabel="Maximum absolute relative error (%)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            xlabel="Minimum transit time $t_0$ (yr)",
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
            ylabel="Maximum absolute relative error (%)",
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
                f"$t_0={config.time_curve_shift:g}$ yr"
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
