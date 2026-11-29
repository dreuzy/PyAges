# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file runs reachability analysis and calibration for a single-date case.

"""Apply enabled calibration methods to an already prepared single-date context.

Reachability sampling evaluates the configured LPM across parameter space before
fitting, showing which tracer combinations the model can produce. Calibration
then builds one shared scientific problem and runs deterministic inversion,
Simplex/FUQ, and Metropolis--Hastings over isolated prepared clones.

Each method writes only beneath its staged result directory, while the returned
mapping keeps its calibrated sample table available to later reporting steps.
This module does not publish the stage or write the terminal run manifest.
"""

from __future__ import annotations

import copy
from pathlib import Path

import pandas as pd

from pyages.calibration.exploration.systematic import SystematicSampling
from pyages.calibration.schema import FORWARD_UNCERTAINTY_METHOD
from pyages.config.paths import result_subdirectory
from pyages.workflows.runtime.calibration import (
    CalibrationMethodConfigs,
    CalibrationRequest,
    CalibrationResultDestination,
    CalibrationRunResults,
    CalibrationSelection,
    CalibrationTargetSpec,
    ResultLayout,
    run_calibration_methods,
)
from pyages.workflows.single_date.context import SingleDateContext


def _lpm_directory_override(context: SingleDateContext) -> Path | None:
    """Preserve explicit test/config overrides and omit the schema default."""
    return getattr(
        context.params.lpm,
        "directory_override",
        context.params.lpm.directory,
    )


def _calibration_display(context: SingleDateContext, output_directory: Path):
    """Return isolated display settings for one method or MH stage."""
    display = copy.deepcopy(context.saved_display)
    display.directory = output_directory
    return display


def reachable_concentrations(context: SingleDateContext) -> pd.DataFrame | None:
    """Compute the reachable model space when enabled."""
    if not context.params.run.reachable_concentrations:
        return None
    display = copy.deepcopy(context.saved_display)
    display.directory = result_subdirectory(
        context.output_directory,
        "reachable_concentrations",
    )
    sampling = SystematicSampling(
        context.params.lpm.models[0],
        context.observations.observation_tracer_names(),
        date=context.observations.frame["date"],
        sample_count=context.params.reachable_concentrations.nmodels,
        display_options=display,
        lpm_directory=_lpm_directory_override(context),
        tracer_data_directory=context.params.tracers.data_directory,
    )
    sampling.compute_concentrations()
    sampling.output()
    return sampling.concentrations_frame()


def _result_layout(context: SingleDateContext) -> ResultLayout:
    """Return the complete stable schema-3 single-date result policy."""
    return ResultLayout(
        preparation_directory=context.output_directory,
        # Directories are intentionally not created here: disabled methods must
        # leave no empty output behind. Execution creates only selected
        # destinations when it clones the prepared target.
        deterministic_inversion=CalibrationResultDestination(
            context.output_directory / "Deterministic_Inversion"
        ),
        simplex=CalibrationResultDestination(
            context.output_directory / FORWARD_UNCERTAINTY_METHOD
        ),
        metropolis_hastings=CalibrationResultDestination(
            context.output_directory / "Metropolis_Hastings"
        ),
    )


def _calibration_request(context: SingleDateContext) -> CalibrationRequest:
    """Translate one single-date context into the shared execution contract."""
    return CalibrationRequest(
        target=CalibrationTargetSpec(
            observations=context.observations,
            lpm_type=context.params.lpm.models[0],
            lpm_directory=_lpm_directory_override(context),
            tracer_data_directory=context.params.tracers.data_directory,
            missing_error_relative_fraction=context.params.data.missing_error_rel,
        ),
        selection=CalibrationSelection(
            deterministic_inversion=context.params.run.deterministic_inversion,
            simplex=context.params.run.simplex,
            metropolis_hastings=context.params.run.metropolis_hastings,
        ),
        methods=CalibrationMethodConfigs(
            deterministic_inversion=context.params.calibration.deterministic_inversion,
            simplex=context.params.calibration.simplex,
            metropolis_hastings=context.params.calibration.metropolis_hastings,
        ),
        layout=_result_layout(context),
        display_factory=lambda directory: _calibration_display(context, directory),
    )


def run_all_calibrations(context: SingleDateContext) -> CalibrationRunResults:
    """Run all enabled methods over one shared pristine prepared target."""
    return run_calibration_methods(_calibration_request(context))


__all__ = [
    "reachable_concentrations",
    "run_all_calibrations",
]
