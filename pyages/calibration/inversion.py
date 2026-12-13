# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file exposes deterministic LPM inversion with an explicit residual
# objective, independent comparison metrics, and complete optimizer provenance.

"""Run deterministic LPM inversion against a prepared calibration problem.

The physical forward model belongs to :class:`CalibrationProblem`; the
objective used to select one solution is supplied separately as an
:class:`~pyages.calibration.objective.ObjectiveSpec`.  Posterior sampling keeps
its existing Gaussian target and does not use this deterministic entry point.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass
from time import perf_counter
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Literal, TypeAlias

import numpy as np
from scipy.optimize import minimize

from pyages.calibration.objective import (
    ObjectiveSpec,
    comparison_metrics,
    scaled_residuals,
)
from pyages.calibration.problem import CalibrationProblem
from pyages.convolution.errors import ConvolutionError

if TYPE_CHECKING:
    from pyages.lpm.core.lpm_base import LpmBase

OptimizerName = Literal["powell", "nelder-mead", "l-bfgs-b"]
ParameterValues: TypeAlias = Mapping[str, float] | Sequence[float]

_SCIPY_METHODS: dict[OptimizerName, str] = {
    "powell": "Powell",
    "nelder-mead": "Nelder-Mead",
    "l-bfgs-b": "L-BFGS-B",
}
_DEFAULT_OPTIONS: dict[OptimizerName, dict[str, float | int]] = {
    "powell": {"xtol": 1e-8, "ftol": 1e-10, "maxiter": 2000},
    "nelder-mead": {"xatol": 1e-8, "fatol": 1e-8, "maxiter": 2000},
    "l-bfgs-b": {"ftol": 1e-12, "maxiter": 2000},
}
_POWELL_ZERO_DIRECTION_ERROR = (
    "zero-size array to reduction operation maximum which has no identity"
)


def _immutable_mapping(values: Mapping[str, Any]) -> Mapping[str, Any]:
    """Return an immutable detached mapping for a public result record."""
    return MappingProxyType(deepcopy(dict(values)))


def _json_compatible(value: Any, *, path: str = "$") -> Any:
    """Return a detached JSON value or reject unsupported provenance data."""
    if isinstance(value, np.ndarray):
        return _json_compatible(value.tolist(), path=path)
    if isinstance(value, np.generic):
        return _json_compatible(value.item(), path=path)
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not np.isfinite(value):
            raise ValueError(f"{path} must contain only finite numeric values")
        return value
    if isinstance(value, Mapping):
        converted: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"{path} contains a non-string mapping key: {key!r}")
            converted[key] = _json_compatible(item, path=f"{path}.{key}")
        return converted
    if isinstance(value, (list, tuple)):
        return [
            _json_compatible(item, path=f"{path}[{index}]")
            for index, item in enumerate(value)
        ]
    raise TypeError(
        f"{path} contains a value that cannot be represented in JSON: "
        f"{type(value).__name__}"
    )


@dataclass(frozen=True, slots=True)
class ResidualRecord:
    """One observation and its residuals at the selected optimum.

    ``residual`` is ``modeled - observed`` in concentration units.
    ``relative_residual`` divides that value by the absolute observation (with
    the configured floor), while ``standardized_residual`` divides it by the
    reported one-standard-deviation uncertainty. ``observation_key`` preserves
    the prepared problem's tracer/date identity and ordering.
    """

    observation_key: str
    observed: float
    modeled: float
    error: float
    residual: float
    relative_residual: float
    standardized_residual: float

    def to_dict(self) -> dict[str, str | float]:
        """Return a detached JSON-compatible residual record."""
        return {
            "observation_key": self.observation_key,
            "observed": self.observed,
            "modeled": self.modeled,
            "error": self.error,
            "residual": self.residual,
            "relative_residual": self.relative_residual,
            "standardized_residual": self.standardized_residual,
        }


@dataclass(frozen=True, slots=True)
class InversionAttempt:
    """Auditable outcome of one optimizer start.

    ``initial_parameters`` and a valid returned ``parameters`` mapping use the
    LPM's canonical parameter order. ``parameters`` is ``None`` when the
    optimizer returns a malformed or non-finite candidate. ``success`` requires
    both the optimizer success flag and a valid candidate whose objective can
    be recomputed; ``objective_value`` never trusts an optimizer-reported
    cached value.
    """

    initial_parameters: Mapping[str, float]
    parameters: Mapping[str, float] | None
    objective_value: float
    success: bool
    status: int
    message: str
    iterations: int
    evaluations: int
    runtime_seconds: float

    def to_dict(self) -> dict[str, Any]:
        """Return detached JSON-compatible optimizer provenance."""
        return {
            "initial_parameters": dict(self.initial_parameters),
            "parameters": (None if self.parameters is None else dict(self.parameters)),
            "objective_value": (
                self.objective_value if np.isfinite(self.objective_value) else None
            ),
            "success": self.success,
            "status": self.status,
            "message": self.message,
            "iterations": self.iterations,
            "evaluations": self.evaluations,
            "runtime_seconds": self.runtime_seconds,
        }


@dataclass(frozen=True, slots=True)
class InversionResult:
    """Selected deterministic solution with comparison and audit data.

    The result selects the lowest finite objective among successful attempts.
    If no optimizer reports success, it retains the best finite failed attempt
    with ``success=False`` so callers can inspect it rather than losing the
    numerical evidence. Parameter, metric, and option mappings are detached
    read-only snapshots; :meth:`to_dict` creates a mutable JSON-compatible
    representation. ``target_sha256`` identifies the prepared scientific
    target on which all starts were evaluated.
    """

    parameters: Mapping[str, float]
    objective: ObjectiveSpec
    objective_value: float
    metrics: Mapping[str, float]
    residuals: tuple[ResidualRecord, ...]
    optimizer: OptimizerName
    optimizer_options: Mapping[str, Any]
    success: bool
    status: int
    message: str
    iterations: int
    evaluations: int
    runtime_seconds: float
    best_attempt_index: int
    attempts: tuple[InversionAttempt, ...]
    fixed_parameters: Mapping[str, float]
    target_sha256: str

    @property
    def objective_name(self) -> str:
        """Return the stable loss-and-scale identifier."""
        return self.objective.name

    @property
    def chi_square(self) -> float:
        """Return the uncertainty-standardized squared residual sum."""
        return float(self.metrics["chi_square"])

    @property
    def normalized_residual_rms(self) -> float:
        r"""Return :math:`\sqrt{\chi^2/n}` without a degrees-of-freedom correction."""
        return float(self.metrics["normalized_residual_rms"])

    def summary(self) -> dict[str, str | float | bool]:
        """Return the explicit scalar objective and comparison fields.

        ``obj_function`` is retained as a compatibility alias for the
        historical workflow diagnostic ``normalized_residual_rms``. It is not
        the selected deterministic ``objective_value`` except by coincidence.
        """
        return {
            "objective_name": self.objective_name,
            "objective_value": float(self.objective_value),
            "loss": self.objective.loss,
            "scale": self.objective.scale,
            "relative_floor": float(self.objective.relative_floor),
            "chi_square": self.chi_square,
            "normalized_residual_rms": self.normalized_residual_rms,
            "obj_function": self.normalized_residual_rms,
            "success": self.success,
        }

    def to_dict(self) -> dict[str, Any]:
        """Return a detached JSON-compatible inversion result."""
        payload = {
            "parameters": dict(self.parameters),
            "objective": self.objective.to_dict(),
            **self.summary(),
            "metrics": dict(self.metrics),
            "residuals": [record.to_dict() for record in self.residuals],
            "optimizer": self.optimizer,
            "optimizer_options": dict(self.optimizer_options),
            "status": self.status,
            "message": self.message,
            "iterations": self.iterations,
            "evaluations": self.evaluations,
            "runtime_seconds": self.runtime_seconds,
            "best_attempt_index": self.best_attempt_index,
            "attempts": [attempt.to_dict() for attempt in self.attempts],
            "fixed_parameters": dict(self.fixed_parameters),
            "target_sha256": self.target_sha256,
        }
        converted = _json_compatible(payload)
        assert isinstance(converted, dict)
        return converted


def _parameter_vector(
    values: ParameterValues,
    *,
    names: Sequence[str],
) -> np.ndarray:
    """Return one finite vector in canonical LPM parameter order.

    A mapping is reordered by ``names`` and must contain exactly those keys; a
    sequence is assumed to already follow that order.
    """
    if isinstance(values, Mapping):
        missing = sorted(set(names) - set(values))
        extra = sorted(set(values) - set(names))
        if missing or extra:
            raise ValueError(
                "Initial parameter names must exactly match the LPM "
                f"(missing={missing}, extra={extra})"
            )
        raw = [values[name] for name in names]
    else:
        raw = values
    try:
        vector = np.asarray(raw, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("Initial parameters must be numeric") from exc
    if vector.shape != (len(names),):
        raise ValueError(
            f"Expected {len(names)} initial parameters, got shape {vector.shape}"
        )
    if not np.all(np.isfinite(vector)):
        raise ValueError("Initial parameters must be finite")
    return vector


def _resolved_starts(
    problem: CalibrationProblem,
    starts: Sequence[ParameterValues] | None,
) -> tuple[np.ndarray, ...]:
    """Return detached starts that lie within every calibration range.

    When ``starts`` is omitted, the initial values declared by the LPM parameter
    configuration are used as the single start.
    """
    problem.ensure_prepared()
    assert problem.lpm is not None
    names = problem.lpm.get_param_names()
    requested: Sequence[ParameterValues]
    if starts is None:
        requested = [problem.lpm.param_init()]
    else:
        if len(starts) == 0:
            raise ValueError("starts must contain at least one parameter vector")
        requested = starts
    resolved = tuple(_parameter_vector(value, names=names) for value in requested)
    for vector in resolved:
        if not problem.lpm.param_within_calibration_range_array(vector):
            raise ValueError(
                "Initial parameters must lie inside every calibration range: "
                f"{vector.tolist()}"
            )
    return resolved


def _optimizer_options(
    optimizer: OptimizerName,
    options: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Merge detached, JSON-serializable overrides over optimizer defaults."""
    effective: dict[str, Any] = dict(_DEFAULT_OPTIONS[optimizer])
    if options is not None:
        effective.update(deepcopy(dict(options)))
    _json_compatible(effective, path="optimizer_options")
    return effective


def _optimizer_candidate(
    raw: Any,
    *,
    parameter_names: Sequence[str],
) -> tuple[np.ndarray, Mapping[str, float] | None]:
    """Normalize an optimizer candidate and flag malformed output with ``None``."""
    try:
        candidate = np.asarray(raw, dtype=float)
    except (TypeError, ValueError):
        return np.asarray([], dtype=float), None
    if candidate.shape != (len(parameter_names),) or not np.all(np.isfinite(candidate)):
        return candidate, None
    parameters = _immutable_mapping(
        dict(zip(parameter_names, candidate.tolist(), strict=True))
    )
    return candidate, parameters


def _residual_records(
    problem: CalibrationProblem,
    observed: np.ndarray,
    modeled: np.ndarray,
    errors: np.ndarray,
    *,
    relative_floor: float,
) -> tuple[ResidualRecord, ...]:
    """Build one immutable raw, relative, and standardized residual per row."""
    relative = scaled_residuals(
        observed,
        modeled,
        errors,
        scale="relative",
        relative_floor=relative_floor,
    )
    standardized = scaled_residuals(
        observed,
        modeled,
        errors,
        scale="uncertainty",
        relative_floor=relative_floor,
    )
    raw = modeled - observed
    return tuple(
        ResidualRecord(
            observation_key=key,
            observed=float(observation),
            modeled=float(prediction),
            error=float(error),
            residual=float(residual),
            relative_residual=float(relative_value),
            standardized_residual=float(standardized_value),
        )
        for key, observation, prediction, error, residual, relative_value, standardized_value in zip(
            problem.observations.observation_keys(),
            observed,
            modeled,
            errors,
            raw,
            relative,
            standardized,
            strict=True,
        )
    )


def _cached_objective(
    problem: CalibrationProblem,
    lpm: LpmBase,
    objective: ObjectiveSpec,
    observed: np.ndarray,
    errors: np.ndarray,
    *,
    penalize_convolution_errors: bool,
) -> Callable[[np.ndarray], float]:
    """Return a deterministic scalar objective for one private LPM copy.

    Bounded Powell can revisit an identical point after a line search. Reusing
    the exact scalar keeps its convergence test deterministic and avoids a
    zero-direction failure observed with SciPy 1.18 on Linux.
    """
    cache: dict[tuple[float, ...], float] = {}

    def evaluate(parameters: np.ndarray) -> float:
        candidate = np.asarray(parameters, dtype=float)
        cache_key = tuple(float(value) for value in candidate)
        if cache_key in cache:
            lpm.set_param_from_array(candidate)
            return cache[cache_key]
        try:
            modeled = problem.predict_for_lpm(lpm, candidate)
            value = objective.evaluate(observed, modeled, errors)
        except ConvolutionError:
            if not penalize_convolution_errors:
                raise
            value = 1.0e100
        cache[cache_key] = value
        return value

    return evaluate


def _powell_recovery_options(options: Mapping[str, Any]) -> dict[str, Any]:
    """Translate bounded Powell controls for a Nelder-Mead recovery."""
    recovery: dict[str, Any] = dict(_DEFAULT_OPTIONS["nelder-mead"])
    for name in ("maxiter", "maxfev", "disp", "return_all"):
        if name in options:
            recovery[name] = deepcopy(options[name])
    if "xtol" in options:
        recovery["xatol"] = deepcopy(options["xtol"])
    if "ftol" in options:
        recovery["fatol"] = deepcopy(options["ftol"])
    return recovery


def _minimize_with_powell_recovery(
    evaluate: Callable[[np.ndarray], float],
    initial: np.ndarray,
    *,
    optimizer: OptimizerName,
    bounds: Sequence[tuple[float, float]],
    options: Mapping[str, Any],
) -> tuple[Any, str | None]:
    """Run the requested optimizer and recover one SciPy Powell defect."""
    try:
        return (
            minimize(
                evaluate,
                initial.copy(),
                method=_SCIPY_METHODS[optimizer],
                bounds=bounds,
                options=options,
            ),
            None,
        )
    except ValueError as error:
        if optimizer != "powell" or str(error) != _POWELL_ZERO_DIRECTION_ERROR:
            raise

    recovery = minimize(
        evaluate,
        initial.copy(),
        method=_SCIPY_METHODS["nelder-mead"],
        bounds=bounds,
        options=_powell_recovery_options(options),
    )
    return (
        recovery,
        "bounded Powell failed with a zero direction; recovered with Nelder-Mead",
    )


@dataclass(frozen=True, slots=True)
class _PreparedInversion:
    """Inputs shared unchanged by every optimizer start and final verification."""

    problem: CalibrationProblem
    objective: ObjectiveSpec
    optimizer: OptimizerName
    observed: np.ndarray
    errors: np.ndarray
    parameter_names: tuple[str, ...]
    bounds: tuple[tuple[float, float], ...]
    options: Mapping[str, Any]
    penalize_convolution_errors: bool


def _run_inversion_attempt(
    prepared: _PreparedInversion,
    initial: np.ndarray,
) -> InversionAttempt:
    """Run and independently verify one optimizer start."""
    problem = prepared.problem
    assert problem.lpm is not None
    working_lpm = deepcopy(problem.lpm)
    evaluate = _cached_objective(
        problem,
        working_lpm,
        prepared.objective,
        prepared.observed,
        prepared.errors,
        penalize_convolution_errors=prepared.penalize_convolution_errors,
    )

    attempt_start = perf_counter()
    optimization, recovery_message = _minimize_with_powell_recovery(
        evaluate,
        initial.copy(),
        optimizer=prepared.optimizer,
        bounds=prepared.bounds,
        options=prepared.options,
    )
    attempt_runtime = perf_counter() - attempt_start
    candidate, candidate_parameters = _optimizer_candidate(
        optimization.x,
        parameter_names=prepared.parameter_names,
    )
    valid = candidate_parameters is not None and (
        problem.lpm.param_within_calibration_range_array(candidate)
    )
    recomputed = float("inf")
    if valid:
        # Verify the physical forward model instead of trusting OptimizeResult.fun.
        verification_lpm = deepcopy(problem.lpm)
        try:
            predictions = problem.predict_for_lpm(verification_lpm, candidate)
            recomputed = prepared.objective.evaluate(
                prepared.observed,
                predictions,
                prepared.errors,
            )
            valid = np.isfinite(recomputed)
        except ConvolutionError:
            if not prepared.penalize_convolution_errors:
                raise
            valid = False
    message = str(optimization.message)
    if recovery_message is not None:
        message = f"{recovery_message}; {message}"
    if not valid:
        message = f"{message}; optimizer returned an invalid candidate"
    return InversionAttempt(
        initial_parameters=_immutable_mapping(
            dict(zip(prepared.parameter_names, initial.tolist(), strict=True))
        ),
        parameters=candidate_parameters,
        objective_value=float(recomputed),
        success=bool(optimization.success) and bool(valid),
        status=int(getattr(optimization, "status", -1)),
        message=message,
        iterations=int(getattr(optimization, "nit", 0)),
        evaluations=int(getattr(optimization, "nfev", 0)),
        runtime_seconds=float(attempt_runtime),
    )


def _select_best_attempt(
    attempts: Sequence[InversionAttempt],
) -> tuple[int, InversionAttempt]:
    """Prefer the lowest successful objective, then the lowest finite failure."""
    selectable = [
        (index, attempt)
        for index, attempt in enumerate(attempts)
        if attempt.success and np.isfinite(attempt.objective_value)
    ]
    if not selectable:
        selectable = [
            (index, attempt)
            for index, attempt in enumerate(attempts)
            if np.isfinite(attempt.objective_value)
        ]
    if not selectable:
        raise RuntimeError("Every inversion attempt returned an invalid result")
    selected = min(selectable, key=lambda item: item[1].objective_value)
    if selected[1].parameters is None:
        raise RuntimeError("The selected inversion attempt has no parameter vector")
    return selected


def _build_inversion_result(
    prepared: _PreparedInversion,
    attempts: Sequence[InversionAttempt],
    best_index: int,
    *,
    runtime_seconds: float,
    target_sha256: str,
) -> InversionResult:
    """Re-evaluate the selected attempt and assemble its auditable result."""
    problem = prepared.problem
    assert problem.lpm is not None
    best = attempts[best_index]
    assert best.parameters is not None
    selected_vector = np.asarray(
        [best.parameters[name] for name in prepared.parameter_names],
        dtype=float,
    )
    modeled = np.asarray(
        problem.predict_for_lpm(deepcopy(problem.lpm), selected_vector),
        dtype=float,
    )
    selected_objective = prepared.objective.evaluate(
        prepared.observed,
        modeled,
        prepared.errors,
    )
    metrics = comparison_metrics(
        prepared.observed,
        modeled,
        prepared.errors,
        relative_floor=prepared.objective.relative_floor,
    )
    return InversionResult(
        parameters=_immutable_mapping(best.parameters),
        objective=prepared.objective,
        objective_value=float(selected_objective),
        metrics=_immutable_mapping(metrics),
        residuals=_residual_records(
            problem,
            prepared.observed,
            modeled,
            prepared.errors,
            relative_floor=prepared.objective.relative_floor,
        ),
        optimizer=prepared.optimizer,
        optimizer_options=_immutable_mapping(prepared.options),
        success=best.success,
        status=best.status,
        message=best.message,
        iterations=best.iterations,
        evaluations=best.evaluations,
        runtime_seconds=float(runtime_seconds),
        best_attempt_index=best_index,
        attempts=tuple(attempts),
        fixed_parameters=_immutable_mapping(problem.lpm.calibration_fixed_parameters()),
        target_sha256=target_sha256,
    )


def invert_lpm(
    problem: CalibrationProblem,
    *,
    objective: ObjectiveSpec | None = None,
    optimizer: OptimizerName = "powell",
    starts: Sequence[ParameterValues] | None = None,
    options: Mapping[str, Any] | None = None,
    penalize_convolution_errors: bool = False,
) -> InversionResult:
    """Invert one prepared LPM using an explicit deterministic objective.

    Parameters
    ----------
    problem
        Prepared scientific target. Its committed LPM is never mutated by the
        optimization; each start receives a private working copy.
    objective
        Residual loss and scaling. The historical uncertainty-weighted squared
        L2 objective is used when omitted.
    optimizer
        Bounded SciPy optimizer: ``"powell"``, ``"nelder-mead"``, or
        ``"l-bfgs-b"``. ``"powell"`` is the derivative-free default suitable
        for paired L1/L2 comparisons; L1 is not differentiable at zero.
    starts
        Optional parameter vectors or complete name/value mappings. Every start
        must lie inside the LPM calibration ranges. The LPM YAML initial vector
        is used when omitted.
    options
        Options for the selected SciPy method. Caller values override PyAges'
        deterministic tolerances and iteration limit; both inputs and recorded
        effective options are detached from the caller's mapping.
    penalize_convolution_errors
        When true, proposals whose forward evaluation raises
        :class:`~pyages.convolution.errors.ConvolutionError` receive a large
        finite objective penalty and the optimizer may continue. The default
        remains strict and propagates the modeling error.

    Returns
    -------
    InversionResult
        Best finite successful attempt when available, otherwise the best
        finite failed attempt with ``success=False``. All attempts, residuals,
        comparison metrics, and target identity remain available for review.

    Raises
    ------
    RuntimeError
        If ``problem`` is not prepared or every optimizer start returns an
        unusable candidate.
    TypeError
        If ``objective`` is neither :class:`ObjectiveSpec` nor ``None``.
    ValueError
        If the optimizer name, starts, or objective controls are invalid.

    Notes
    -----
    Each start operates on a private LPM copy, so the LPM committed to
    ``problem`` is never changed. Candidate predictions and objective values
    are recomputed from a fresh copy before selection rather than trusting
    ``OptimizeResult.fun``. This entry point performs deterministic point
    estimation only; Simplex workflow output and the FUQ/MH posterior target
    retain their historical uncertainty-weighted chi-square convention.
    """
    problem.ensure_prepared()
    if not isinstance(objective, (ObjectiveSpec, type(None))):
        raise TypeError("objective must be an ObjectiveSpec or None")
    if optimizer not in _SCIPY_METHODS:
        raise ValueError(f"Unknown optimizer: {optimizer!r}")
    assert problem.lpm is not None

    objective_spec = objective or ObjectiveSpec.pyages_default()
    observed, errors = problem.prepared_observation_arrays()
    initial_vectors = _resolved_starts(problem, starts)
    effective_options = _optimizer_options(optimizer, options)
    prepared = _PreparedInversion(
        problem=problem,
        objective=objective_spec,
        optimizer=optimizer,
        observed=observed,
        errors=errors,
        parameter_names=tuple(problem.lpm.get_param_names()),
        bounds=tuple(problem.lpm.get_calibration_ranges().values()),
        options=effective_options,
        penalize_convolution_errors=bool(penalize_convolution_errors),
    )
    target_sha256 = problem.target_signature().sha256
    total_start = perf_counter()
    attempts = tuple(
        _run_inversion_attempt(prepared, initial) for initial in initial_vectors
    )
    best_index, _ = _select_best_attempt(attempts)
    runtime = perf_counter() - total_start
    return _build_inversion_result(
        prepared,
        attempts,
        best_index,
        runtime_seconds=runtime,
        target_sha256=target_sha256,
    )


__all__ = [
    "InversionAttempt",
    "InversionResult",
    "OptimizerName",
    "ResidualRecord",
    "invert_lpm",
]
