# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Define the strict schema for temporal workflow configuration."""

from __future__ import annotations

from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from pyages.config._models_base import BaseConfigModel
from pyages.config._models_base import (
    reject_boolean_number as _reject_boolean_number,
)
from pyages.config._models_calibration import (
    DeterministicInversionCfg,
    MetropolisHastingsCfg,
    SimplexCfg,
    TracerSourceCfg,
    validate_fixed_parameters,
)
from pyages.config.paths import validate_path_component

TEMPORAL_VALID_MODES = {"span", "successive"}


class TemporalDataCfg(BaseConfigModel):
    """Dataset inputs (file path + optional relative error)."""

    file: str = Field(..., min_length=1)
    error_rel: float | None = Field(default=None, gt=0.0, lt=1.0)
    missing_error_rel: float = Field(default=0.01, gt=0.0, lt=1.0)


class TemporalReportingCfg(BaseConfigModel):
    """Toggle plot outputs."""

    temporal: bool = False
    distributions: bool = False
    concentrations_2d: bool = False


class TemporalRunCfg(BaseConfigModel):
    """Calibration methods selected for a temporal workflow.

    The defaults deliberately reproduce every schema-3 temporal configuration
    written before this section existed: MH remains enabled and the two newly
    available methods remain disabled.
    """

    deterministic_inversion: bool = False
    simplex: bool = False
    metropolis_hastings: bool = True


class TemporalWorkflowCfg(BaseConfigModel):
    """Workflow control (span vs successive)."""

    kind: Literal["temporal"]
    mode: str = "span"

    @field_validator("mode")
    @classmethod
    def _validate_mode(cls, value: str) -> str:
        if value not in TEMPORAL_VALID_MODES:
            raise ValueError(
                f"workflow.mode must be one of {sorted(TEMPORAL_VALID_MODES)}"
            )
        return value


class TemporalLpmCfg(BaseConfigModel):
    """LPM selection and optional parameter directory override."""

    models: list[str] | None = None
    directory: str | None = None

    @field_validator("models")
    @classmethod
    def _validate_model_list(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        normalized = [model.strip() for model in value]
        if not normalized or any(not model for model in normalized):
            raise ValueError("lpm.models must contain non-empty model names")
        if len(normalized) != len(set(normalized)):
            raise ValueError("lpm.models must not contain duplicate models")
        return [
            validate_path_component(model, label="lpm.models item")
            for model in normalized
        ]


class TemporalOutputCfg(BaseConfigModel):
    """Results location (default root or explicit directory)."""

    use_default: bool = True
    directory: str | None = None
    study_name: str = Field(
        default="temporal", min_length=1, pattern=r"^[A-Za-z0-9_.-]+$"
    )

    @field_validator("study_name")
    @classmethod
    def _validate_study_name(cls, value: str) -> str:
        return validate_path_component(value, label="output.study_name")

    @model_validator(mode="after")
    def _require_directory_when_not_default(self) -> Self:
        if not self.use_default and (
            self.directory is None or not self.directory.strip()
        ):
            raise ValueError("output.directory must be set when use_default is false.")
        return self


class TemporalCalibrationCfg(BaseConfigModel):
    """Inference and temporal sampling controls for a temporal workflow."""

    fixed_parameters: dict[str, float] = Field(default_factory=dict)
    exploration_resolution: int = Field(default=20, ge=1)
    posterior_draw_count: int = Field(default=10, ge=0)
    deterministic_inversion: DeterministicInversionCfg = Field(
        default_factory=DeterministicInversionCfg
    )
    simplex: SimplexCfg = Field(default_factory=SimplexCfg)
    metropolis_hastings: MetropolisHastingsCfg = Field(
        default_factory=MetropolisHastingsCfg
    )

    _strict_numeric_controls = field_validator(
        "exploration_resolution",
        "posterior_draw_count",
        mode="before",
    )(_reject_boolean_number)
    _validate_fixed_parameters = field_validator("fixed_parameters", mode="before")(
        validate_fixed_parameters
    )


class TemporalConfig(BaseConfigModel):
    """Top-level configuration for a temporal calibration workflow."""

    schema_version: Literal[3]
    data: TemporalDataCfg
    run: TemporalRunCfg = Field(default_factory=TemporalRunCfg)
    calibration: TemporalCalibrationCfg = Field(default_factory=TemporalCalibrationCfg)
    reporting: TemporalReportingCfg = Field(default_factory=TemporalReportingCfg)
    workflow: TemporalWorkflowCfg
    lpm: TemporalLpmCfg = Field(default_factory=TemporalLpmCfg)
    tracers: TracerSourceCfg = Field(default_factory=TracerSourceCfg)
    output: TemporalOutputCfg = Field(default_factory=TemporalOutputCfg)

    @model_validator(mode="after")
    def _require_one_calibration_method(self) -> Self:
        if not any(
            (
                self.run.deterministic_inversion,
                self.run.simplex,
                self.run.metropolis_hastings,
            )
        ):
            raise ValueError(
                "run must enable at least one calibration method: "
                "deterministic_inversion, simplex, or metropolis_hastings"
            )
        return self


__all__ = [
    "TEMPORAL_VALID_MODES",
    "TemporalCalibrationCfg",
    "TemporalConfig",
    "TemporalDataCfg",
    "TemporalLpmCfg",
    "TemporalOutputCfg",
    "TemporalReportingCfg",
    "TemporalRunCfg",
    "TemporalWorkflowCfg",
]
