# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file renders temporal reports from completed calibration results.

"""Write temporal figures and chronicles without running calibration methods.

The calibration adapter returns typed method results and their actual output
directories. Reporting consumes those results after scientific execution has
completed, so display changes cannot alter target preparation or method order.
"""

from __future__ import annotations

from pathlib import Path

from pyages.calibration.schema import METROPOLIS_HASTINGS_METHOD
from pyages.concentrations import Concentrations
from pyages.config.models import TemporalReportingCfg
from pyages.config.runtime import DisplayOptions
from pyages.lpm.plotting.sample_diagnostics import plot_concentration_diagnostics
from pyages.reporting.chronicles import export_calibrated_chronicles
from pyages.reporting.plots import plot_parameter_summary
from pyages.workflows.runtime.calibration import CalibrationRunResults


def _reporting_display(
    output_directory: Path,
    figures_cfg: TemporalReportingCfg,
) -> DisplayOptions:
    """Return isolated display settings for temporal presentation outputs."""
    display = DisplayOptions()
    display.text = False
    display.figure = bool(figures_cfg.temporal or figures_cfg.distributions)
    display.figure_save = True
    display.figure_close = True
    display.directory = str(output_directory)
    return display


def _automatic_draw_count(
    results: CalibrationRunResults,
    *,
    historical_mh_nsteps: int | None,
) -> int:
    """Resolve automatic report draws without making calibration depend on MH.

    MH keeps its historical ``nsteps / 50`` rule for output compatibility.
    When only another sample-producing method ran, its available table size
    provides the method-neutral automatic scale instead.
    """
    if (
        historical_mh_nsteps is not None
        and METROPOLIS_HASTINGS_METHOD in results.sample_tables
    ):
        return max(min(int(historical_mh_nsteps / 50), 5000), 10)

    sample_counts = [
        len(result.samples.frame)
        for result in results.method_results
        if result.samples is not None
    ]
    if not sample_counts:
        return 10
    return max(min(max(sample_counts), 5000), 10)


def render_calibration_results(
    observations: Concentrations,
    lpm_type: str,
    output_directory: Path,
    results: CalibrationRunResults,
    figures_cfg: TemporalReportingCfg,
    *,
    posterior_draw_count: int,
    historical_mh_nsteps: int | None = None,
    tracer_data_directory: Path | None = None,
) -> None:
    """Render every enabled temporal report from completed method results."""
    sample_tables = dict(results.sample_tables)
    if not sample_tables:
        return

    draw_count = int(posterior_draw_count)
    if draw_count <= 0:
        draw_count = _automatic_draw_count(
            results,
            historical_mh_nsteps=historical_mh_nsteps,
        )
    display = _reporting_display(output_directory, figures_cfg)

    if figures_cfg.temporal:
        for method_name, lpm_results in sample_tables.items():
            export_calibrated_chronicles(
                observations,
                lpm_results,
                method_name,
                display,
                posterior_draw_count=draw_count,
                tracer_data_dir=tracer_data_directory,
            )

    if not figures_cfg.distributions:
        return

    first_results = next(iter(sample_tables.values()))
    figure = plot_parameter_summary(
        sample_tables,
        param_names=first_results.get_param_names(),
        filename=output_directory / "parameter_summary.png",
        title=f"{lpm_type}: calibrated parameter distributions",
    )
    import matplotlib.pyplot as plt

    plt.close(figure)
    if not figures_cfg.concentrations_2d:
        return

    for result in results.method_results:
        if result.samples is None:
            continue
        plot_concentration_diagnostics(
            result.samples,
            self_method=result.method,
            concentrations_reference=observations,
            directory=result.output_directory,
        )


__all__ = ["render_calibration_results"]
