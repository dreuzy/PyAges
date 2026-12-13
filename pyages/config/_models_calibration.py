# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Define calibration and tracer-source configuration shared by workflows."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from pyages.config._mh_proposal_controls import (
    BOUNDED_LOGIT_COORDINATES,
    MULTIPLE_STEP_SIZES,
    PHYSICAL_COORDINATES,
    SINGLE_STEP_SIZE,
    normalize_proposal_controls,
)
from pyages.config._models_base import BaseConfigModel
from pyages.config._models_base import (
    reject_boolean_number as _reject_boolean_number,
)
from pyages.config._models_base import resolve_path as _resolve_path
from pyages.config.sampling_schedule import (
    maximum_split_ess,
    strict_retained_sample_count,
    validate_tempered_fallback_schedule,
)


class TracerSourceCfg(BaseConfigModel):
    """Optional tracer data override shared by all launcher workflows."""

    data_directory: Path | None = None

    @field_validator("data_directory")
    @classmethod
    def _resolve_tracer_dir(cls, value: Path | None, info):
        if value is None:
            return None
        return _resolve_path(value, info)


def validate_fixed_parameters(value: object) -> object:
    """Reject ambiguous names and boolean values before numeric coercion."""
    if value is None or not isinstance(value, dict):
        return value
    for name, parameter_value in value.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("fixed parameter names must be non-empty strings")
        if name != name.strip():
            raise ValueError(
                "fixed parameter names must not contain surrounding whitespace"
            )
        if isinstance(parameter_value, bool):
            raise ValueError(f"fixed parameter {name!r} must be numeric, not boolean")
    return value


class MHInitializationCfg(BaseConfigModel):
    """Initial-state policy shared by every MH workflow.

    The default ``bounds_stratified`` policy has the same meaning for one or
    several chains. Use ``explicit`` when a study requires fixed starts.
    """

    strategy: Literal[
        "prior_sample",
        "bounds_stratified",
        "explicit",
    ] = "bounds_stratified"
    explicit_starts: list[dict[str, float]] | None = None
    max_attempts: int = Field(default=100, ge=1)

    _strict_max_attempts = field_validator("max_attempts", mode="before")(
        _reject_boolean_number
    )

    @field_validator("explicit_starts", mode="before")
    @classmethod
    def _reject_boolean_explicit_values(cls, value: object) -> object:
        if value is None:
            return value
        if not isinstance(value, list):
            return value
        for chain_index, state in enumerate(value, start=1):
            if not isinstance(state, dict):
                continue
            boolean_names = [
                name for name, item in state.items() if isinstance(item, bool)
            ]
            if boolean_names:
                raise ValueError(
                    "initialization.explicit_starts contains boolean parameter "
                    f"values in chain {chain_index}: {boolean_names}"
                )
        return value

    @model_validator(mode="after")
    def _validate_explicit_starts(self) -> Self:
        if self.strategy == "explicit" and not self.explicit_starts:
            raise ValueError(
                "initialization.explicit_starts is required for the explicit strategy"
            )
        if self.strategy != "explicit" and self.explicit_starts is not None:
            raise ValueError(
                "initialization.explicit_starts is accepted only for the explicit "
                "strategy"
            )
        return self


class MHProposalTuningCfg(BaseConfigModel):
    """Pre-production tuning used to derive one fixed proposal.

    Short preliminary chains estimate a covariance after separate within-chain
    centering. ``relative_ridge`` regularizes that covariance and
    ``proposal_multiplier='auto'`` selects ``2.38 / sqrt(dimension)``. These
    tuning draws are excluded from the posterior and saved only when requested.
    """

    enabled: bool = False
    nsteps: int = Field(default=2000, ge=4)
    burn_in: float = Field(default=0.5, ge=0.0, lt=1.0)
    relative_ridge: float = Field(default=1.0e-6, ge=0.0, allow_inf_nan=False)
    proposal_multiplier: float | Literal["auto"] = "auto"
    save_samples: bool = False

    _strict_numeric_controls = field_validator(
        "nsteps",
        "burn_in",
        "relative_ridge",
        mode="before",
    )(_reject_boolean_number)

    @field_validator("proposal_multiplier", mode="before")
    @classmethod
    def _validate_proposal_multiplier(
        cls, value: float | Literal["auto"]
    ) -> float | Literal["auto"]:
        if value == "auto":
            return value
        if isinstance(value, bool):
            raise ValueError("proposal_tuning.proposal_multiplier must not be boolean")
        if not math.isfinite(value) or value <= 0.0:
            raise ValueError(
                "proposal_tuning.proposal_multiplier must be positive or 'auto'"
            )
        return value

    @model_validator(mode="after")
    def _require_covariance_draws(self) -> Self:
        if (
            self.enabled
            and strict_retained_sample_count(self.nsteps, self.burn_in, 1) < 2
        ):
            raise ValueError(
                "proposal_tuning nsteps and burn_in must retain at least two "
                "covariance draws"
            )
        return self


class MHProposalCfg(BaseConfigModel):
    """User-facing controls for production-chain proposal moves.

    The preliminary tuning phase learns the direction, correlation, and
    reference amplitude of the moves. This block chooses whether production
    uses one or several move amplitudes and whether it works in physical or
    bounded-logit coordinates.
    """

    strategy: Literal["single_step_size", "multiple_step_sizes"] = SINGLE_STEP_SIZE
    coordinates: Literal["physical", "bounded_logit"] = PHYSICAL_COORDINATES
    step_size_multipliers: tuple[float, ...] | None = None
    step_size_probabilities: tuple[float, ...] | None = None

    @field_validator(
        "step_size_multipliers",
        "step_size_probabilities",
        mode="before",
    )
    @classmethod
    def _reject_boolean_step_size_values(cls, value: object) -> object:
        """Reject YAML booleans before Pydantic coerces them to floats."""
        if value is None or isinstance(value, (str, bytes)):
            return value
        try:
            values = tuple(value)  # type: ignore[arg-type]
        except TypeError:
            return value
        if any(isinstance(item, bool) for item in values):
            raise ValueError("proposal step-size vectors must not contain booleans")
        return value

    @model_validator(mode="after")
    def _validate_proposal_controls(self) -> Self:
        multipliers, probabilities = normalize_proposal_controls(
            strategy=self.strategy,
            coordinates=self.coordinates,
            step_size_multipliers=self.step_size_multipliers,
            step_size_probabilities=self.step_size_probabilities,
        )
        self.step_size_multipliers = multipliers
        self.step_size_probabilities = probabilities
        return self

    @property
    def requires_tuning(self) -> bool:
        """Return whether the selected behavior needs a learned covariance."""
        return (
            self.strategy == MULTIPLE_STEP_SIZES
            or self.coordinates == BOUNDED_LOGIT_COORDINATES
        )


class MHDiagnosticsCfg(BaseConfigModel):
    """Qualification gates applied to retained production chains.

    Qualification requires R-hat strictly below ``max_rhat``, both ESS values
    at or above their minima, and a finite mean MCSE. Disabling
    ``require_convergence`` permits explicit exploratory pooling but does not
    skip diagnostic calculation or persistence.
    """

    max_rhat: float = Field(default=1.01, gt=1.0, allow_inf_nan=False)
    min_bulk_ess: float = Field(default=300.0, gt=0.0, allow_inf_nan=False)
    min_tail_ess: float = Field(default=300.0, gt=0.0, allow_inf_nan=False)
    require_convergence: bool = True

    _strict_numeric_thresholds = field_validator(
        "max_rhat",
        "min_bulk_ess",
        "min_tail_ess",
        mode="before",
    )(_reject_boolean_number)


class MHTemperedFallbackCfg(BaseConfigModel):
    """Optional pyPESTO rescue used only after ordinary MH fails diagnostics."""

    enabled: bool = False
    temperatures: int = Field(default=6, ge=2)
    samples: int = Field(default=2_000, ge=1)
    burn_in: float = Field(default=0.2, ge=0.0, lt=1.0, allow_inf_nan=False)
    thinning: int = Field(default=1, ge=1)
    max_temperature: float = Field(default=100.0, gt=1.0, allow_inf_nan=False)

    _strict_numeric_controls = field_validator(
        "temperatures",
        "samples",
        "burn_in",
        "thinning",
        "max_temperature",
        mode="before",
    )(_reject_boolean_number)

    def retained_sample_count(self) -> int:
        """Return the number of retained cold draws per ensemble."""
        return strict_retained_sample_count(
            self.samples,
            self.burn_in,
            self.thinning,
        )


class MetropolisHastingsCfg(BaseConfigModel):
    """Complete, unambiguous controls for a one-to-many-chain MH run.

    The same fields and runner are used for one or several chains. Inter-chain
    diagnostics apply only when ``chains >= 2``. ``seed=None`` requests a new
    random master seed, which is recorded with the result for replay.
    """

    nsteps: int = Field(default=5000, ge=1)
    burn_in: float = Field(default=0.2, ge=0.0, lt=1.0)
    thinning: int = Field(default=10, ge=1)
    seed: int | None = Field(default=12345, ge=0)
    chains: int = Field(default=1, ge=1)
    prior_option: bool = False
    likelihood: bool = True
    display_traj: bool = False
    max_convolution_error_rejections: int = Field(default=0, ge=0)
    initialization: MHInitializationCfg = Field(default_factory=MHInitializationCfg)
    proposal_tuning: MHProposalTuningCfg = Field(default_factory=MHProposalTuningCfg)
    proposal: MHProposalCfg = Field(default_factory=MHProposalCfg)
    diagnostics: MHDiagnosticsCfg = Field(default_factory=MHDiagnosticsCfg)
    tempered_fallback: MHTemperedFallbackCfg = Field(
        default_factory=MHTemperedFallbackCfg
    )

    _strict_numeric_controls = field_validator(
        "nsteps",
        "burn_in",
        "thinning",
        "seed",
        "chains",
        "max_convolution_error_rejections",
        mode="before",
    )(_reject_boolean_number)

    @model_validator(mode="after")
    def _validate_run_schedule(self) -> Self:
        """Reject schedules that cannot provide the requested diagnostics."""
        if self.proposal.requires_tuning and not self.proposal_tuning.enabled:
            raise ValueError(
                "non-default proposal controls require proposal_tuning.enabled=true"
            )
        starts = self.initialization.explicit_starts
        if starts is not None and len(starts) != self.chains:
            raise ValueError(
                "initialization.explicit_starts must contain one state per chain"
            )
        retained_count = strict_retained_sample_count(
            self.nsteps, self.burn_in, self.thinning
        )
        if retained_count == 0:
            raise ValueError(
                "nsteps, burn_in, and thinning must retain at least one MH draw"
            )
        if self.chains > 1 and retained_count < 8:
            raise ValueError(
                "MH with several chains must retain at least eight draws per chain"
            )
        if self.chains > 1 and self.diagnostics.require_convergence:
            maximum_ess = maximum_split_ess(self.chains, retained_count)
            if (
                self.diagnostics.min_bulk_ess > maximum_ess
                or self.diagnostics.min_tail_ess > maximum_ess
            ):
                raise ValueError(
                    "MH ESS thresholds exceed the maximum split-draw ESS of "
                    f"{maximum_ess:.6g}; increase nsteps, reduce thinning, or "
                    "disable required convergence for an exploratory run"
                )
        self._validate_tempered_fallback()
        if self.initialization.strategy == "prior_sample" and not self.prior_option:
            raise ValueError("prior_sample initialization requires prior_option=true")
        return self

    def _validate_tempered_fallback(self) -> None:
        """Validate fallback requirements against the enclosing MH schedule."""
        fallback = self.tempered_fallback
        validate_tempered_fallback_schedule(
            enabled=fallback.enabled,
            chains=self.chains,
            require_convergence=self.diagnostics.require_convergence,
            retained_sample_count=fallback.retained_sample_count(),
            min_bulk_ess=self.diagnostics.min_bulk_ess,
            min_tail_ess=self.diagnostics.min_tail_ess,
        )


class SimplexCfg(BaseConfigModel):
    """Simplex / forward-uncertainty calibration options shared by workflows."""

    init_multiples_n: int = Field(default=3, ge=1)
    fuq_n: int = Field(default=30, ge=1)


class DeterministicInversionCfg(BaseConfigModel):
    """Explicit objective and optimizer for deterministic point estimation.

    This configuration is consumed only when
    ``run.deterministic_inversion`` is true. It is deliberately separate from
    Metropolis--Hastings, whose likelihood remains the historical Gaussian
    chi-square target.
    """

    loss: Literal["l1", "l2"] = "l2"
    scale: Literal["absolute", "relative", "uncertainty"] = "uncertainty"
    relative_floor: float = Field(default=1.0e-12, gt=0.0, allow_inf_nan=False)
    optimizer: Literal["powell", "nelder-mead", "l-bfgs-b"] = "powell"

    _strict_relative_floor = field_validator("relative_floor", mode="before")(
        _reject_boolean_number
    )


__all__ = [
    "DeterministicInversionCfg",
    "MHDiagnosticsCfg",
    "MHInitializationCfg",
    "MHProposalTuningCfg",
    "MHProposalCfg",
    "MHTemperedFallbackCfg",
    "MetropolisHastingsCfg",
    "SimplexCfg",
    "TracerSourceCfg",
    "validate_fixed_parameters",
]
