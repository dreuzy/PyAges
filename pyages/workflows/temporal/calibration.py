# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file calibrates one LPM for one case of a temporal workflow.

"""Run selected calibration methods for one temporal model and case.

Dates remain part of the shared scientific target. This adapter translates
temporal workflow settings into the same deterministic inversion, Simplex/FUQ,
and MH execution request used by the single-date workflow. Presentation,
run-level status, case iteration, provenance, and publication remain separate.
"""

from __future__ import annotations

from pathlib import Path

from pyages.calibration.schema import FORWARD_UNCERTAINTY_METHOD
from pyages.concentrations import Concentrations
from pyages.config.models import (
    TemporalCalibrationCfg,
    TemporalRunCfg,
)
from pyages.config.runtime import DisplayOptions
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


def _prepare_display(
    output_directory: Path,
    save_figures: bool,
) -> DisplayOptions:
    """Create method-output options without rendering workflow reports."""
    display = DisplayOptions()
    display.text = False
    display.figure = save_figures
    display.figure_save = True
    display.figure_close = True
    display.directory = str(output_directory)
    return display


def run_model_calibration(
    observations: Concentrations,
    lpm_type: str,
    output_directory: Path,
    lpm_directory: Path | None,
    calibration_cfg: TemporalCalibrationCfg,
    run_cfg: TemporalRunCfg | None = None,
    tracer_data_directory: Path | None = None,
    *,
    save_method_figures: bool = False,
) -> CalibrationRunResults:
    """Calibrate one LPM against one dated observation case and write outputs.

    Dates remain part of the prepared scientific target, so inversion, Simplex,
    and MH use the same execution function as the single-date workflow. The
    historical temporal MH calibration directory remains ``output_directory``;
    newly available methods receive explicit method subdirectories.

    The returned object retains every completed method result for the separate
    reporting step. Configuration, preparation, calibration, and convergence
    failures propagate unchanged to the workflow runner.
    """
    if run_cfg is None:
        run_cfg = TemporalRunCfg()
    return run_calibration_methods(
        CalibrationRequest(
            target=CalibrationTargetSpec(
                observations=observations,
                lpm_type=lpm_type,
                lpm_directory=lpm_directory,
                tracer_data_directory=tracer_data_directory,
                sample_count=int(calibration_cfg.exploration_resolution),
                explore_reachable=False,
                fixed_parameters=getattr(calibration_cfg, "fixed_parameters", {}),
            ),
            selection=CalibrationSelection(
                deterministic_inversion=run_cfg.deterministic_inversion,
                simplex=run_cfg.simplex,
                metropolis_hastings=run_cfg.metropolis_hastings,
            ),
            methods=CalibrationMethodConfigs(
                deterministic_inversion=calibration_cfg.deterministic_inversion,
                simplex=calibration_cfg.simplex,
                metropolis_hastings=calibration_cfg.metropolis_hastings,
            ),
            layout=ResultLayout(
                preparation_directory=output_directory,
                deterministic_inversion=CalibrationResultDestination(
                    output_directory / "Deterministic_Inversion"
                ),
                simplex=CalibrationResultDestination(
                    output_directory / FORWARD_UNCERTAINTY_METHOD,
                    write_target_signature=True,
                ),
                # Compatibility contract: temporal MH calibration artifacts
                # have historically lived directly at the LPM root.
                metropolis_hastings=CalibrationResultDestination(output_directory),
            ),
            display_factory=lambda directory: _prepare_display(
                directory,
                save_method_figures,
            ),
        )
    )


__all__ = ["run_model_calibration"]
