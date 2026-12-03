# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file prepares one workflow-neutral scientific target and runs every
# enabled calibration method over isolated clones of that target.

"""Shared calibration execution for single-date and temporal workflows.

Observation dates belong to :class:`~pyages.calibration.problem.CalibrationProblem`
and its tracer convolutions, not to a workflow-specific algorithm.  This module
therefore receives one arbitrary dated observation table, prepares its target
once, and gives deterministic inversion, Simplex/FUQ, and MH independent clones.
Output placement remains an injected compatibility policy so existing workflow
layouts can differ without changing scientific execution.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path

from pyages.calibration.inversion import InversionResult, invert_lpm
from pyages.calibration.methods.mh import (
    MHConvergenceError,
    MHProposalEvaluationError,
)
from pyages.calibration.methods.simplex import FORWARD_UNCERTAINTY, Simplex
from pyages.calibration.objective import ObjectiveSpec
from pyages.calibration.outputs import write_calibrated_result
from pyages.calibration.problem import CalibrationProblem
from pyages.calibration.schema import (
    FORWARD_UNCERTAINTY_METHOD,
    METROPOLIS_HASTINGS_METHOD,
)
from pyages.concentrations import Concentrations
from pyages.config.models import (
    DeterministicInversionCfg,
    MetropolisHastingsCfg,
    SimplexCfg,
)
from pyages.config.runtime import DisplayOptions
from pyages.lpm.samples import LpmSampleTable
from pyages.workflows.runtime.mh import run_mh_calibration

DETERMINISTIC_INVERSION_METHOD = "Deterministic_Inversion"

DisplayFactory = Callable[[Path], DisplayOptions]


@dataclass(frozen=True, slots=True)
class CalibrationSelection:
    """Workflow-neutral enable flags for the three supported methods."""

    deterministic_inversion: bool = False
    simplex: bool = False
    metropolis_hastings: bool = False

    @property
    def any_enabled(self) -> bool:
        """Whether at least one method must receive a prepared target."""
        return any(
            (
                self.deterministic_inversion,
                self.simplex,
                self.metropolis_hastings,
            )
        )


@dataclass(frozen=True, slots=True)
class CalibrationResultDestination:
    """One method directory and its explicit provenance-writing policy."""

    directory: Path
    write_target_signature: bool = False


@dataclass(frozen=True, slots=True)
class ResultLayout:
    """Complete output policy selected by a workflow compatibility layer.

    ``preparation_directory`` is deliberately method-neutral. Preparing a
    scientific target must not depend on whether MH happens to be selected.
    Each method destination then owns both its path and any additional target
    signature sidecar required by that workflow's result contract.
    """

    preparation_directory: Path
    deterministic_inversion: CalibrationResultDestination
    simplex: CalibrationResultDestination
    metropolis_hastings: CalibrationResultDestination


@dataclass(frozen=True, slots=True)
class CalibrationTargetSpec:
    """Scientific inputs and preparation controls shared by every method."""

    observations: Concentrations
    lpm_type: str
    lpm_directory: Path | None = None
    tracer_data_directory: Path | None = None
    missing_error_relative_fraction: float = 0.01
    sample_count: int = 1000
    explore_objective: bool = True
    explore_reachable: bool = True
    fixed_parameters: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Detach fixed parameter values from caller-owned mutable mappings."""
        object.__setattr__(self, "fixed_parameters", dict(self.fixed_parameters))


@dataclass(frozen=True, slots=True)
class CalibrationMethodConfigs:
    """Validated numerical configuration for the three supported methods."""

    deterministic_inversion: DeterministicInversionCfg
    simplex: SimplexCfg
    metropolis_hastings: MetropolisHastingsCfg


@dataclass(frozen=True, slots=True)
class CalibrationRequest:
    """Everything needed to run selected methods on one calibration target."""

    target: CalibrationTargetSpec
    selection: CalibrationSelection
    methods: CalibrationMethodConfigs
    layout: ResultLayout
    display_factory: DisplayFactory


@dataclass(frozen=True, slots=True)
class CalibrationMethodResult:
    """Completed result of one method over one immutable scientific target."""

    method: str
    output_directory: Path
    target_sha256: str
    samples: LpmSampleTable | None = None
    inversion: InversionResult | None = None


@dataclass(frozen=True, slots=True)
class CalibrationRunResults:
    """Ordered completed method results from one case/LPM calibration run."""

    method_results: tuple[CalibrationMethodResult, ...] = ()

    @property
    def sample_tables(self) -> Mapping[str, LpmSampleTable]:
        """Return sample-producing methods in execution order."""
        return {
            result.method: result.samples
            for result in self.method_results
            if result.samples is not None
        }

    @property
    def deterministic_inversion(self) -> InversionResult | None:
        """Return the deterministic result when that method was enabled."""
        for result in self.method_results:
            if result.inversion is not None:
                return result.inversion
        return None

    @property
    def completed_methods(self) -> tuple[str, ...]:
        """Return stable method identifiers in execution order."""
        return tuple(result.method for result in self.method_results)


@dataclass(frozen=True, slots=True)
class CalibrationFailureState:
    """Typed workflow progress attached to an unchanged scientific error."""

    completed: CalibrationRunResults = CalibrationRunResults()


_FAILURE_STATE_ATTRIBUTE = "_pyages_calibration_failure_state"


def record_calibration_failure_state(
    error: BaseException,
    completed: CalibrationRunResults,
) -> None:
    """Attach typed partial calibration results without replacing ``error``."""
    setattr(
        error,
        _FAILURE_STATE_ATTRIBUTE,
        CalibrationFailureState(completed),
    )


def calibration_failure_state(error: BaseException) -> CalibrationFailureState:
    """Return typed partial results recorded before ``error`` was raised."""
    state = getattr(error, _FAILURE_STATE_ATTRIBUTE, None)
    if state is None:
        return CalibrationFailureState()
    if not isinstance(state, CalibrationFailureState):
        raise TypeError("Invalid calibration failure state attached to exception")
    return state


class PreparedCalibrationTarget:
    """Pristine prepared problem cloned independently for every method/stage."""

    def __init__(
        self,
        template: CalibrationProblem,
        display_factory: DisplayFactory,
    ) -> None:
        """Capture one prepared template and its immutable target identity."""
        template.ensure_prepared()
        self._template = template
        self._display_factory = display_factory
        self._signature = template.target_signature()
        self._target_sha256 = self._signature.sha256

    @classmethod
    def prepare(
        cls,
        target: CalibrationTargetSpec,
        *,
        template_directory: Path,
        display_factory: DisplayFactory,
    ) -> PreparedCalibrationTarget:
        """Prepare the reusable immutable portion of one scientific target."""
        template = CalibrationProblem(
            target.observations,
            target.lpm_type,
            display_options=display_factory(template_directory),
            lpm_directory=target.lpm_directory,
            tracer_data_directory=target.tracer_data_directory,
            missing_error_relative_fraction=target.missing_error_relative_fraction,
            sample_count=target.sample_count,
            explore_objective=target.explore_objective,
            explore_reachable=target.explore_reachable,
            fixed_parameters=target.fixed_parameters,
        ).prepare()
        return cls(template, display_factory)

    @property
    def target_sha256(self) -> str:
        """Return the exact identity shared by every method clone."""
        return self._target_sha256

    def clone(self, directory: Path) -> CalibrationProblem:
        """Return an isolated mutable problem writing below ``directory``."""
        problem = self._template.clone_prepared(
            display_options=self._display_factory(directory)
        )
        if problem.target_signature() != self._signature:
            raise RuntimeError("A calibration clone changed the scientific target")
        return problem

    def write_signature(self, directory: Path) -> None:
        """Persist the complete target identity for a newly introduced output."""
        directory.mkdir(parents=True, exist_ok=True)
        payload = {
            "sha256": self._target_sha256,
            "signature": asdict(self._signature),
        }
        (directory / "calibration_target.json").write_text(
            json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
            encoding="utf-8",
        )


def _write_inversion_result(directory: Path, result: InversionResult) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "inversion_result.json").write_text(
        json.dumps(result.to_dict(), indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def run_calibration_methods(request: CalibrationRequest) -> CalibrationRunResults:
    """Prepare once and run every selected method over independent clones.

    Execution order is deterministic: point inversion, Simplex/FUQ, then MH.
    This preserves the established single-date ordering while ensuring no method
    can mutate the pristine template or influence a later method's initial state.
    """
    if not request.selection.any_enabled:
        return CalibrationRunResults()

    target = PreparedCalibrationTarget.prepare(
        request.target,
        template_directory=request.layout.preparation_directory,
        display_factory=request.display_factory,
    )
    method_results: list[CalibrationMethodResult] = []

    if request.selection.deterministic_inversion:
        destination = request.layout.deterministic_inversion
        problem = target.clone(destination.directory)
        result = invert_lpm(
            problem,
            objective=ObjectiveSpec(
                loss=request.methods.deterministic_inversion.loss,
                scale=request.methods.deterministic_inversion.scale,
                relative_floor=request.methods.deterministic_inversion.relative_floor,
            ),
            optimizer=request.methods.deterministic_inversion.optimizer,
        )
        _write_inversion_result(destination.directory, result)
        if destination.write_target_signature:
            target.write_signature(destination.directory)
        method_results.append(
            CalibrationMethodResult(
                method=DETERMINISTIC_INVERSION_METHOD,
                output_directory=destination.directory,
                target_sha256=target.target_sha256,
                inversion=result,
            )
        )

    if request.selection.simplex:
        destination = request.layout.simplex
        method = Simplex(
            FORWARD_UNCERTAINTY,
            init_multiples_n=request.methods.simplex.init_multiples_n,
            fuq_n=request.methods.simplex.fuq_n,
        )
        problem = target.clone(destination.directory)
        samples = method.run(problem)
        write_calibrated_result(method, problem, samples)
        if destination.write_target_signature:
            target.write_signature(destination.directory)
        method_results.append(
            CalibrationMethodResult(
                method=FORWARD_UNCERTAINTY_METHOD,
                output_directory=destination.directory,
                target_sha256=target.target_sha256,
                samples=samples,
            )
        )

    if request.selection.metropolis_hastings:
        destination = request.layout.metropolis_hastings

        def problem_builder(directory: Path) -> CalibrationProblem:
            return target.clone(directory)

        try:
            samples = run_mh_calibration(
                request.methods.metropolis_hastings,
                destination.directory,
                problem_builder,
            )
        except (MHConvergenceError, MHProposalEvaluationError) as error:
            # Preserve already completed deterministic/Simplex evidence without
            # wrapping or changing the public MH exception type.
            record_calibration_failure_state(
                error,
                CalibrationRunResults(tuple(method_results)),
            )
            raise
        if destination.write_target_signature:
            target.write_signature(destination.directory)
        method_results.append(
            CalibrationMethodResult(
                method=METROPOLIS_HASTINGS_METHOD,
                output_directory=destination.directory,
                target_sha256=target.target_sha256,
                samples=samples,
            )
        )

    return CalibrationRunResults(tuple(method_results))


__all__ = [
    "CalibrationFailureState",
    "CalibrationMethodConfigs",
    "CalibrationMethodResult",
    "CalibrationRequest",
    "CalibrationResultDestination",
    "CalibrationRunResults",
    "CalibrationSelection",
    "CalibrationTargetSpec",
    "DETERMINISTIC_INVERSION_METHOD",
    "PreparedCalibrationTarget",
    "ResultLayout",
    "calibration_failure_state",
    "record_calibration_failure_state",
    "run_calibration_methods",
]
