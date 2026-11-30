# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file exports tracer histories predicted by calibrated LPM samples.

"""Evaluate calibrated models through time and export their tracer chronicles.

For each available calibration result, a reproducible subset of LPM realizations
is convolved over a common calendar interval. Their histories can be plotted
against dated observations and are also combined into tables that retain each
model realization separately.

Probability-density samples and LPM statistics are written beside the chronicle
outputs in the method's result directory. Numerical tables remain available when
figure generation is disabled, keeping scientific export independent of the
workflow's display policy.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np

from pyages._plotting import finalize_figure
from pyages.concentrations import Concentrations
from pyages.concentrations.plotting import plot_concentration_chronicles_summary
from pyages.concentrations.series import merge_model_into_table, normalize_series
from pyages.concentrations.temporal import (
    evaluate_temporal_predictions,
    summarize_temporal_realizations,
)
from pyages.convolution import ConvolutionTracers
from pyages.data_io.concentrations import (
    save_concentrations_table,
    save_distributions_tables,
)

if TYPE_CHECKING:
    from pyages.config.runtime import DisplayOptions
    from pyages.lpm.samples.table import LpmSampleTable


def export_calibrated_results(
    observations: Concentrations,
    lpm_results: LpmSampleTable,
    method: str,
    display: DisplayOptions,
    posterior_draw_count: int,
    tracer_data_dir: str | Path | None = None,
    *,
    include_concentration_histories: bool = True,
) -> None:
    """
    Export selected calibrated models and optionally their tracer histories.

    Parameters
    ----------
    observations : Concentrations
        Tracer concentrations table.
    lpm_results : LpmSampleTable
        LPM parameter distribution.
    method : str
        Label used for output folder/filenames.
    display : DisplayOptions
        Display options (save/close behavior).
    posterior_draw_count : int
        Number of LPM realizations to sample.
    tracer_data_dir : str or pathlib.Path, optional
        Explicit tracer-data root. When omitted, normal built-in/plugin
        resolution is used.
    include_concentration_histories : bool, optional
        Evaluate, serialize, and plot time-dependent tracer predictions. Set
        this to ``False`` when only the shared LPM distribution tables are
        required, as in the single-date workflow.

    Figures
    -------
    One figure containing tracer subplots.
    """
    if isinstance(posterior_draw_count, bool) or not isinstance(
        posterior_draw_count, int
    ):
        raise TypeError("posterior_draw_count must be an integer")
    if posterior_draw_count < 1:
        raise ValueError("posterior_draw_count must be at least 1")
    if display.directory is None:
        raise ValueError("display.directory must be configured for export")
    output_directory = Path(display.directory) / method

    # Selection is reproducible by default and returns independent model copies,
    # so convolution cannot mutate the stored calibration samples.
    lpm_list, pdf, lpm_statistics = lpm_results.select(
        count=posterior_draw_count,
        resolution=1000,
    )
    if not lpm_list:
        raise ValueError("The LPM result table did not yield any model realizations")
    save_distributions_tables(pdf, lpm_statistics, output_directory)
    if not include_concentration_histories:
        return

    tracer_names = observations.unique_tracer_names()
    # All unique tracers share the latest observation date because this export
    # evaluates complete histories rather than independent sampling rows.
    tracers = ConvolutionTracers(
        names=tracer_names,
        date=max(observations.frame["date"]),
        tracer_data_dir=tracer_data_dir,
    )
    tracers.validate_observation_units(observations)

    start_year = 1960
    end_year = max(observations.frame["date"])
    realizations = evaluate_temporal_predictions(
        tracers,
        lpm_list,
        start_year,
        end_year,
    )

    # Starting without a date grid lets validated outer merges construct the
    # deterministic union produced by every tracer and realization.
    merged_all_models = None
    fig = None
    if display.figure:
        n_tracers = len(tracer_names)
        ncols = min(3, max(n_tracers, 1))
        nrows = int(np.ceil(n_tracers / ncols))
        fig, axs = plt.subplots(
            nrows,
            ncols,
            figsize=(6.3 * ncols, 4.0 * nrows),
        )
        plot_concentration_chronicles_summary(
            axs,
            observations,
            summarize_temporal_realizations(realizations),
        )

    for i, realization in enumerate(realizations, start=1):
        series_by_tracer = normalize_series(realization)
        merged_all_models = merge_model_into_table(
            merged_all_models, series_by_tracer, model_id=i
        )

    if fig is not None:
        fig.tight_layout()
        finalize_figure(
            fig,
            display.figure_path("concentration_times.png", method=method),
            close=display.figure_close,
        )

    if merged_all_models is None:
        raise RuntimeError("Temporal realizations produced no concentration table")
    outfile_data = output_directory / "concentrations_all_models.txt"
    save_concentrations_table(merged_all_models, outfile_data)


def export_calibrated_chronicles(
    observations: Concentrations,
    lpm_results: LpmSampleTable,
    method: str,
    display: DisplayOptions,
    posterior_draw_count: int,
    tracer_data_dir: str | Path | None = None,
) -> None:
    """Export calibrated results with their time-dependent tracer histories."""
    export_calibrated_results(
        observations,
        lpm_results,
        method,
        display,
        posterior_draw_count,
        tracer_data_dir,
    )


__all__ = ["export_calibrated_chronicles", "export_calibrated_results"]
