# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file prepares validated inputs and staging for a temporal workflow.

"""Build the shared context for a temporal workflow from its YAML configuration.

Preparation resolves observation and data directories, validates the requested
LPM names, loads dated concentrations, and fills missing measurement errors by
the configured policy. Plotting is configured and a private result stage is
created only after the scientific inputs are usable.

The resulting context is reused across temporal cases and model calibrations.
It also identifies every dataset, model definition, and tracer resource whose
contents must be included in terminal provenance.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from pyages._scalar_conversion import scalar_float
from pyages.calibration.problem import resolve_observation_errors
from pyages.concentrations import Concentrations
from pyages.concentrations.schema import ERROR_COLUMN
from pyages.config.loading import load_yaml_mapping, resolve_from
from pyages.config.models import (
    TemporalConfig,
    TemporalLpmCfg,
    TemporalOutputCfg,
)
from pyages.config.paths import (
    ROOT_DIRECTORY_RESULTS,
    configuration_directory,
    result_subdirectory,
    validate_path_component,
)
from pyages.lpm.factory import resolve_lpm_parameter_directory
from pyages.tracer.factory import resolve_tracer_data_directory
from pyages.workflows.runtime import ResultRun, begin_staged_result_run

DEFAULT_LPMS = ["exp_shifted", "ig", "ig_shifted"]


@dataclass(frozen=True)
class TemporalContext:
    """Resolved configuration and inputs for one temporal workflow."""

    config_path: Path
    configuration_directory: Path
    params: TemporalConfig
    dataset_path: Path
    mode: str
    models: list[str]
    lpm_directory: Path | None
    observations: Concentrations
    result_run: ResultRun
    output_directory: Path


def _load_params_validated(path: Path) -> TemporalConfig:
    """Load and validate a temporal workflow configuration."""
    try:
        return TemporalConfig.model_validate(
            load_yaml_mapping(path),
            context={"root_dir": path.parent},
        )
    except ValidationError as exc:
        raise ValueError(f"Invalid temporal workflow configuration:\n{exc}") from exc


def _results_root(
    results_cfg: TemporalOutputCfg,
    configuration_directory: Path,
) -> Path:
    """Resolve and, when needed, create the configured results root."""
    if results_cfg.use_default:
        return ROOT_DIRECTORY_RESULTS
    directory = results_cfg.directory
    if not directory:
        raise ValueError("output.directory must be set when use_default is false.")
    results_path = resolve_from(configuration_directory, directory)
    results_path.mkdir(parents=True, exist_ok=True)
    return results_path


def _resolve_lpms(
    lpm_cfg: TemporalLpmCfg,
    configuration_directory: Path,
) -> tuple[list[str], Path | None]:
    """Resolve the requested models and their parameter directory."""
    models = DEFAULT_LPMS.copy() if lpm_cfg.models is None else list(lpm_cfg.models)
    if not models:
        raise ValueError("lpm.models must be a non-empty list.")
    models = [
        validate_path_component(model, label="lpm.models item") for model in models
    ]
    directory = None
    if lpm_cfg.directory is not None:
        directory = resolve_from(configuration_directory, lpm_cfg.directory)
        if not directory.is_dir():
            raise ValueError(f"lpm.directory is not a directory: {directory}")
    return models, directory


def _load_concentrations(
    dataset_path: Path,
    error_rel: float | None,
    missing_error_rel: float = 0.01,
    tracer_data_directory: Path | None = None,
) -> Concentrations:
    """Load observations and fill missing relative errors when requested."""
    concentrations = Concentrations.from_file(dataset_path)
    minimum_error = scalar_float(concentrations.frame[ERROR_COLUMN].min())
    if error_rel is not None and minimum_error == 0:
        concentrations.set_relative_errors(float(error_rel))
    if tracer_data_directory is None:
        resolve_observation_errors(
            concentrations,
            missing_error_relative_fraction=missing_error_rel,
        )
    else:
        resolve_observation_errors(
            concentrations,
            tracer_data_directory=tracer_data_directory,
            missing_error_relative_fraction=missing_error_rel,
        )
    return concentrations


def prepare_context(params_path: str | Path) -> TemporalContext:
    """Resolve a temporal configuration into immutable runtime context."""
    config_path = Path(params_path).resolve()
    config_directory = configuration_directory(config_path)
    params = _load_params_validated(config_path)
    tracer_data_directory = params.tracers.data_directory
    if tracer_data_directory is not None and not tracer_data_directory.is_dir():
        raise ValueError(
            f"tracers.data_directory is not a directory: {tracer_data_directory}"
        )
    dataset_path = resolve_from(config_directory, params.data.file)
    if not dataset_path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {dataset_path}")
    models, lpm_directory = _resolve_lpms(
        params.lpm,
        config_directory,
    )
    observations = _load_concentrations(
        dataset_path,
        params.data.error_rel,
        params.data.missing_error_rel,
        tracer_data_directory,
    )
    # Allocate the staging tree only after all scientific inputs required to
    # start the workflow have passed validation and loading.
    results_root = _results_root(params.output, config_directory)
    result_parent = result_subdirectory(
        result_subdirectory(results_root, params.output.study_name),
        dataset_path.stem,
    )
    # Keep the public leaf absent until atomic promotion. Creating an empty leaf
    # here makes its disappearance observable as a false concurrent mutation.
    result_directory = result_parent / params.workflow.mode
    result_run = begin_staged_result_run(result_directory)
    output_directory = result_run.working_directory
    return TemporalContext(
        config_path=config_path,
        configuration_directory=config_directory,
        params=params,
        dataset_path=dataset_path,
        mode=params.workflow.mode,
        models=models,
        lpm_directory=lpm_directory,
        observations=observations,
        result_run=result_run,
        output_directory=output_directory,
    )


def scientific_input_paths(context: TemporalContext) -> list[Path]:
    """Return every observation, model, and tracer resource used by the run."""
    tracer_data_directory = context.params.tracers.data_directory
    return [
        context.dataset_path,
        *(
            resolve_lpm_parameter_directory(model, context.lpm_directory) / model
            for model in context.models
        ),
        *(
            resolve_tracer_data_directory(
                tracer,
                tracer_data_directory,
            )
            / tracer
            for tracer in context.observations.observation_tracer_names()
        ),
    ]


__all__ = ["TemporalContext", "prepare_context", "scientific_input_paths"]
