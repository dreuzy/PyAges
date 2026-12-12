# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file orchestrates temporal calibration from configuration to publication.

"""Execute every case and model requested by a temporal workflow configuration.

The runner prepares shared inputs, partitions observations into their configured
time cases, and calibrates each requested LPM. Optional observation overviews and
per-model diagnostic figures are written inside the private result stage as the
cases complete.

A terminal manifest records success or an accepted convergence failure before
the stage is atomically published. The return value points to the published root,
or directly to its sole case directory when the workflow produced only one case.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from pyages.calibration.methods.mh import (
    MHConvergenceError,
    MHProposalEvaluationError,
)
from pyages.calibration.schema import (
    FORWARD_UNCERTAINTY_METHOD,
    METROPOLIS_HASTINGS_METHOD,
)
from pyages.concentrations import Concentrations
from pyages.config.models import (
    TemporalCalibrationCfg,
    TemporalReportingCfg,
    TemporalRunCfg,
)
from pyages.config.paths import result_subdirectory
from pyages.data_io.concentrations import save_concentrations_table
from pyages.lpm.factory import describe_lpm_provenance
from pyages.reporting.plots import plot_observations_overview
from pyages.tracer.errors import TracerConfigError, TracerDataError
from pyages.tracer.factory import describe_tracer_provenance
from pyages.tracer.registry import TracerRegistryError
from pyages.workflows.runtime import (
    promote_result_run,
    write_result_manifest,
)
from pyages.workflows.runtime._failure_publication import preserve_failure_result
from pyages.workflows.runtime.calibration import (
    DETERMINISTIC_INVERSION_METHOD,
    calibration_failure_state,
)
from pyages.workflows.temporal.calibration import run_model_calibration
from pyages.workflows.temporal.cases import build_case_frames
from pyages.workflows.temporal.context import (
    TemporalContext,
    prepare_context,
    scientific_input_paths,
)
from pyages.workflows.temporal.reporting import render_calibration_results


def _run_temporal_cases(
    observations: Concentrations,
    mode_root: Path,
    mode: str,
    models: list[str],
    lpm_directory: Path | None,
    tracer_data_directory: Path | None,
    run_cfg: TemporalRunCfg,
    calibration_cfg: TemporalCalibrationCfg,
    figures_cfg: TemporalReportingCfg,
    *,
    written_case_directories: list[Path] | None = None,
) -> list[Path]:
    """Execute every observation-subset and LPM combination."""
    if written_case_directories is None:
        written_case_directories = []
    for date_label, frame in build_case_frames(observations, mode):
        case_data = Concentrations.from_dataframe(frame)
        case_directory = result_subdirectory(mode_root, date_label)
        written_case_directories.append(case_directory)
        if figures_cfg.temporal or figures_cfg.distributions:
            figure = plot_observations_overview(
                case_data,
                filename=case_directory / "00_observations_overview.png",
                title="Observed concentrations before calibration",
            )
            import matplotlib.pyplot as plt

            plt.close(figure)
        for lpm_type in models:
            output_directory = result_subdirectory(case_directory, lpm_type)
            results = run_model_calibration(
                observations=case_data,
                lpm_type=lpm_type,
                output_directory=output_directory,
                lpm_directory=lpm_directory,
                tracer_data_directory=tracer_data_directory,
                run_cfg=run_cfg,
                calibration_cfg=calibration_cfg,
                save_method_figures=bool(
                    figures_cfg.temporal or figures_cfg.distributions
                ),
            )
            render_calibration_results(
                case_data,
                lpm_type,
                output_directory,
                results,
                figures_cfg,
                posterior_draw_count=calibration_cfg.posterior_draw_count,
                historical_mh_nsteps=(
                    calibration_cfg.metropolis_hastings.nsteps
                    if run_cfg.metropolis_hastings
                    else None
                ),
                tracer_data_directory=tracer_data_directory,
            )
    return written_case_directories


def _selected_calibrations(context: TemporalContext) -> list[str]:
    """Return the calibration methods selected by the effective configuration."""
    run_cfg = context.params.run
    return [
        method
        for enabled, method in (
            (run_cfg.deterministic_inversion, DETERMINISTIC_INVERSION_METHOD),
            (run_cfg.simplex, FORWARD_UNCERTAINTY_METHOD),
            (run_cfg.metropolis_hastings, METROPOLIS_HASTINGS_METHOD),
        )
        if enabled
    ]


def _manifest_details(
    context: TemporalContext,
    case_directories: list[Path],
) -> dict[str, object]:
    """Return the shared temporal terminal-state metadata."""
    provenance: list[Mapping[str, object]] = []
    for model in context.models:
        try:
            item: Mapping[str, object] = describe_lpm_provenance(
                model,
                context.lpm_directory,
            ).as_dict()
        except OSError as exc:
            item = {"model_name": model, "unavailable_reason": str(exc)}
        provenance.append(item)
    tracer_directory = context.params.tracers.data_directory
    tracer_names = list(dict.fromkeys(context.observations.observation_tracer_names()))
    tracer_provenance: list[object] = []
    for name in tracer_names:
        try:
            tracer_item: object = describe_tracer_provenance(
                name,
                tracer_directory,
            ).as_dict()
        except (
            OSError,
            TracerConfigError,
            TracerDataError,
            TracerRegistryError,
        ) as exc:
            tracer_item = {"tracer_name": name, "unavailable_reason": str(exc)}
        tracer_provenance.append(tracer_item)
    details: dict[str, object] = {
        "dataset": context.dataset_path.name,
        "mode": context.mode,
        "lpms": context.models,
        "lpm_provenance": provenance,
        "tracer_provenance": tracer_provenance,
        "observation_error_policy": {
            "error_rel": context.params.data.error_rel,
            "missing_error_rel": context.params.data.missing_error_rel,
            "transformations": context.observations.error_provenance,
        },
        "case_directories": [
            path.relative_to(context.output_directory).as_posix()
            for path in case_directories
        ],
    }
    details["calibrations"] = _selected_calibrations(context)
    return details


def run_temporal(params_path: str | Path) -> Path:
    """Execute, seal, and publish all cases in a temporal calibration workflow.

    Shared configuration and observations are prepared once, then partitioned
    into the requested temporal cases. Every configured LPM is calibrated inside
    its case directory, with optional figures written into the same private
    result stage. The list of completed case directories becomes part of terminal
    provenance.

    On convergence failure, a sealed failure result containing work completed so
    far is published when possible and the original exception is re-raised with
    its location attached. On success, the whole stage is sealed and atomically
    promoted. The function returns the published root for multiple cases, or the
    published case directory itself when exactly one case was produced.
    """
    context = prepare_context(params_path)
    save_concentrations_table(
        context.observations.frame,
        context.output_directory / "concentrations.txt",
    )
    written_case_directories: list[Path] = []
    # Track completed cases incrementally so a convergence-failure manifest can
    # distinguish preserved results from cases that were never reached.
    try:
        written_case_directories = _run_temporal_cases(
            context.observations,
            context.output_directory,
            context.mode,
            context.models,
            context.lpm_directory,
            context.params.tracers.data_directory,
            context.params.run,
            context.params.calibration,
            context.params.reporting,
            written_case_directories=written_case_directories,
        )
    except (MHConvergenceError, MHProposalEvaluationError) as error:
        details = _manifest_details(context, written_case_directories)
        failure_state = calibration_failure_state(error)
        if failure_state.completed.method_results:
            details["calibrations_completed_before_failure"] = list(
                failure_state.completed.completed_methods
            )
            details["calibrations_attempted"] = [METROPOLIS_HASTINGS_METHOD]
        preserve_failure_result(
            context.result_run,
            workflow="temporal",
            config_path=context.config_path,
            input_paths=scientific_input_paths(context),
            details=details,
            error=error,
        )
        raise
    # Publication occurs only after the root manifest commits every case written
    # by the loop; staged paths are translated to their public equivalents below.
    write_result_manifest(
        context.output_directory,
        workflow="temporal",
        config_path=context.config_path,
        input_paths=scientific_input_paths(context),
        details=_manifest_details(context, written_case_directories),
        run_id=context.result_run.run_id,
    )
    result_directory = promote_result_run(context.result_run)

    if len(written_case_directories) == 1:
        relative_case = written_case_directories[0].relative_to(
            context.output_directory
        )
        return result_directory / relative_case
    return result_directory


__all__ = ["run_temporal"]
