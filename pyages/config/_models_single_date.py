# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Define the strict schema for single-date workflow configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from pyages.config._models_base import BaseConfigModel
from pyages.config._models_base import resolve_path as _resolve_path
from pyages.config._models_calibration import (
    DeterministicInversionCfg,
    MetropolisHastingsCfg,
    SimplexCfg,
    TracerSourceCfg,
    validate_fixed_parameters,
)
from pyages.config.paths import DIRECTORY_LPM_DATA, validate_path_component


class SingleDateDataCfg(BaseConfigModel):
    """Data section of a single-date workflow configuration."""

    name: str = Field(default="example_dataset", min_length=1)
    label: str | None = None
    year: int = 2010
    data_dir: Path = Path("examples/data")
    verbose: bool = True
    missing_error_rel: float = Field(default=0.01, gt=0.0, lt=1.0)

    @field_validator("name")
    @classmethod
    def _validate_name(cls, value: str) -> str:
        return validate_path_component(value, label="data.name")

    @field_validator("data_dir")
    @classmethod
    def _resolve_data_dir(cls, value: Path, info):
        return _resolve_path(value, info)


class SingleDateLpmCfg(BaseConfigModel):
    """Single selected LPM and its parameter directory."""

    models: list[str] = Field(default_factory=lambda: ["dirac_double"])
    directory: Path = Field(default_factory=lambda: DIRECTORY_LPM_DATA)

    @field_validator("models")
    @classmethod
    def _validate_models(cls, value: list[str]) -> list[str]:
        if len(value) != 1:
            raise ValueError("single_date lpm.models must contain exactly one model")
        model = value[0].strip()
        return [validate_path_component(model, label="lpm.models item")]

    @field_validator("directory")
    @classmethod
    def _resolve_lpm_dir(cls, value: Path, info):
        return _resolve_path(value, info)

    @property
    def directory_override(self) -> Path | None:
        """Return the directory only when the YAML explicitly selected it."""
        if "directory" not in self.model_fields_set:
            return None
        return self.directory


class SingleDateRunCfg(BaseConfigModel):
    """Run flags for each step of the workflow."""

    reachable_concentrations: bool = True
    objective_function: bool = True
    deterministic_inversion: bool = False
    metropolis_hastings: bool = True
    simplex: bool = True


class SingleDateReachableCfg(BaseConfigModel):
    """Reachable concentrations sampling options."""

    nmodels: int = Field(default=5000, ge=1)


class SingleDateObjectiveCfg(BaseConfigModel):
    """Objective function sampling options."""

    nmodels: int = Field(default=10000, ge=1)


class SingleDateOutputCfg(BaseConfigModel):
    """Output location for a single-date workflow."""

    use_default: bool = True
    directory: Path | None = None
    study_name: str = Field(
        default="test_cases", min_length=1, pattern=r"^[A-Za-z0-9_.-]+$"
    )

    @field_validator("directory", mode="before")
    @classmethod
    def _resolve_results_directory(cls, value: object, info):
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if not isinstance(value, (str, Path)):
            raise ValueError("output.directory must be a path or null")
        return _resolve_path(Path(value), info)

    @field_validator("study_name")
    @classmethod
    def _validate_study_name(cls, value: str) -> str:
        return validate_path_component(value, label="output.study_name")

    @model_validator(mode="after")
    def _require_directory_when_not_default(self) -> Self:
        if not self.use_default and self.directory is None:
            raise ValueError("output.directory must be set when use_default is false.")
        return self


class SingleDateCalibrationCfg(BaseConfigModel):
    """Calibration methods available to a single-date workflow."""

    fixed_parameters: dict[str, float] = Field(default_factory=dict)
    deterministic_inversion: DeterministicInversionCfg = Field(
        default_factory=DeterministicInversionCfg
    )
    metropolis_hastings: MetropolisHastingsCfg = Field(
        default_factory=MetropolisHastingsCfg
    )
    simplex: SimplexCfg = Field(default_factory=SimplexCfg)

    _validate_fixed_parameters = field_validator("fixed_parameters", mode="before")(
        validate_fixed_parameters
    )


class SingleDateWorkflowCfg(BaseConfigModel):
    """Workflow discriminator used by the command line."""

    kind: Literal["single_date"]


class SingleDateConfig(BaseConfigModel):
    """Full YAML schema for the single-date workflow."""

    schema_version: Literal[3]
    workflow: SingleDateWorkflowCfg
    data: SingleDateDataCfg = Field(default_factory=SingleDateDataCfg)
    lpm: SingleDateLpmCfg = Field(default_factory=SingleDateLpmCfg)
    tracers: TracerSourceCfg = Field(default_factory=TracerSourceCfg)
    run: SingleDateRunCfg = Field(default_factory=SingleDateRunCfg)
    reachable_concentrations: SingleDateReachableCfg = Field(
        default_factory=SingleDateReachableCfg
    )
    objective_function: SingleDateObjectiveCfg = Field(
        default_factory=SingleDateObjectiveCfg
    )
    calibration: SingleDateCalibrationCfg = Field(
        default_factory=SingleDateCalibrationCfg
    )
    output: SingleDateOutputCfg = Field(default_factory=SingleDateOutputCfg)


__all__ = [
    "SingleDateCalibrationCfg",
    "SingleDateConfig",
    "SingleDateDataCfg",
    "SingleDateLpmCfg",
    "SingleDateObjectiveCfg",
    "SingleDateOutputCfg",
    "SingleDateReachableCfg",
    "SingleDateRunCfg",
    "SingleDateWorkflowCfg",
]
