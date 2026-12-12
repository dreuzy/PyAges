# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Run an optional pyPESTO tempered rescue after ordinary MH fails.

The module contains no import-time dependency on pyPESTO.  The backend is
loaded only when an enabled fallback is actually triggered, keeping the normal
Metropolis--Hastings path and the base PyAges installation unchanged.
"""

from __future__ import annotations

import importlib
import json
import math
from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
from dataclasses import replace
from threading import Lock
from time import perf_counter
from typing import Any
from weakref import WeakSet

import numpy as np
import pandas as pd
from packaging.version import InvalidVersion, Version

import pyages.calibration.likelihood as likelihoods
from pyages.calibration.methods.mh.config import MHConfig
from pyages.calibration.methods.mh.errors import (
    MHProposalEvaluationError,
    TemperedFallbackUnavailableError,
)
from pyages.calibration.methods.mh.pilot import (
    automatic_proposal_multiplier,
    pooled_within_chain_covariance,
)
from pyages.calibration.methods.mh.prior import Prior
from pyages.calibration.methods.mh.results import MHChainResult, MHRunRecord
from pyages.calibration.methods.mh.run_config import (
    MHInitializationConfig,
    MHPilotConfig,
    MHProposalConfig,
    MHRunConfig,
    MHTemperedFallbackConfig,
    build_seed_plan,
)
from pyages.calibration.methods.mh.runner import mcmc_diagnostic_outcome
from pyages.calibration.objective import normalized_residual_norm
from pyages.calibration.posterior import PosteriorTarget
from pyages.calibration.problem import CalibrationProblem
from pyages.convolution.errors import ConvolutionError
from pyages.lpm.samples import LpmSampleTable

_ProblemFactory = Callable[[str, int], CalibrationProblem]
_UINT32_MODULUS = 2**32
_PYPESTO_MIN_VERSION = Version("0.8")
_PYPESTO_MAX_VERSION = Version("0.9")
_LEGACY_NUMPY_RNG_LOCK = Lock()


class _FailureBudget:
    """Share one convolution-error budget across a tempered ensemble copy tree."""

    def __init__(self, maximum: int) -> None:
        """Initialize an ensemble-wide maximum and zero failure count."""
        self.maximum = maximum
        self.count = 0

    def __deepcopy__(self, memo: dict[int, object]) -> _FailureBudget:
        del memo
        return self

    def reject(self, error: ConvolutionError, values: np.ndarray) -> float:
        """Return an infinite objective or raise under the native MH policy."""
        if self.maximum == 0:
            raise error
        self.count += 1
        if self.count > self.maximum:
            raise MHProposalEvaluationError(
                "Tempered proposal convolution-error rejection budget exceeded "
                f"after {self.count - 1} rejections; candidate parameters="
                f"{np.asarray(values, dtype=float).tolist()!r}"
            ) from error
        return math.inf


class _NegativeLogPosterior:
    """Adapt a prepared PyAges posterior to pyPESTO's scalar objective API."""

    def __init__(self, target: PosteriorTarget, budget: _FailureBudget) -> None:
        """Bind one prepared target and the shared failure budget."""
        self.target = target
        self.budget = budget
        self.evaluations = 0

    def __call__(self, values: np.ndarray) -> float:
        """Return the finite negative log posterior or pyPESTO's infinity."""
        self.evaluations += 1
        try:
            evaluation = self.target.evaluate_sampler_prepared(
                np.asarray(values, dtype=float).tolist()
            )
        except ConvolutionError as error:
            return self.budget.reject(error, values)
        if not math.isfinite(evaluation.log_posterior):
            return math.inf
        return -float(evaluation.log_posterior)


def _load_pypesto() -> tuple[Any, Any]:
    """Load the optional backend only when the fallback is reached."""
    try:
        pypesto = importlib.import_module("pypesto")
        sample = importlib.import_module("pypesto.sample")
    except ImportError as error:
        raise TemperedFallbackUnavailableError(
            "The tempered fallback was triggered but pyPESTO is not installed. "
            "Install the optional backend with `pip install 'pyages[tempering]'`. "
            "The failed ordinary MH result remains preserved."
        ) from error
    _validate_pypesto_backend(pypesto, sample)
    return pypesto, sample


def _validate_pypesto_backend(pypesto: Any, sample: Any) -> None:
    """Reject an unqualified pyPESTO version or incompatible private API."""
    raw_version = getattr(pypesto, "__version__", None)
    try:
        version = Version(str(raw_version))
    except InvalidVersion as error:
        raise TemperedFallbackUnavailableError(
            "The installed pyPESTO backend has no valid version metadata. "
            "Install the qualified backend with `pip install "
            "'pyages[tempering]'`. The failed ordinary MH result remains "
            "preserved."
        ) from error
    if not _PYPESTO_MIN_VERSION <= version < _PYPESTO_MAX_VERSION:
        raise TemperedFallbackUnavailableError(
            "The tempered fallback requires pyPESTO>=0.8,<0.9, but found "
            f"{version}. Install the qualified backend with `pip install "
            "'pyages[tempering]'`. The failed ordinary MH result remains "
            "preserved."
        )

    missing: list[str] = []
    for name in ("Objective", "Problem"):
        if not callable(getattr(pypesto, name, None)):
            missing.append(f"pypesto.{name}")
    sampler_contracts = {
        "AdaptiveMetropolisSampler": ("_perform_step",),
        "AdaptiveParallelTemperingSampler": (
            "initialize",
            "sample",
            "get_samples",
            "swap_samples",
            "adjust_betas",
        ),
    }
    for class_name, methods in sampler_contracts.items():
        sampler_class = getattr(sample, class_name, None)
        if not isinstance(sampler_class, type):
            missing.append(f"pypesto.sample.{class_name}")
            continue
        for method in methods:
            if not callable(getattr(sampler_class, method, None)):
                missing.append(f"pypesto.sample.{class_name}.{method}")
    if missing:
        raise TemperedFallbackUnavailableError(
            "The installed pyPESTO backend is incompatible with the qualified "
            "tempered-fallback API; missing "
            f"{', '.join(missing)}. Reinstall `pyages[tempering]`. The failed "
            "ordinary MH result remains preserved."
        )


def _instrumented_sampler_classes(sample_module: Any) -> tuple[type[Any], type[Any]]:
    """Return pyPESTO sampler subclasses that expose tempering diagnostics.

    The classes are created only after the optional backend has been imported.
    This keeps importing :mod:`pyages` independent of pyPESTO while recording
    proposal acceptance, swaps, the adapted ladder, and replica flow without
    changing any transition or swap decision.
    """
    adaptive_metropolis = sample_module.AdaptiveMetropolisSampler
    adaptive_tempering = sample_module.AdaptiveParallelTemperingSampler

    class InstrumentedAdaptiveMetropolisSampler(adaptive_metropolis):
        """Count native proposal attempts and state-changing acceptances."""

        def __init__(self, options: dict[str, Any] | None = None) -> None:
            super().__init__(options=options)
            self.proposal_attempts = 0
            self.proposal_acceptances = 0

        def _perform_step(
            self,
            x: np.ndarray,
            lpost: np.ndarray,
            lprior: np.ndarray,
            beta: float,
        ) -> Any:
            previous = np.array(x, dtype=float, copy=True)
            state = super()._perform_step(x, lpost, lprior, beta)
            self.proposal_attempts += 1
            if not np.array_equal(previous, state[0]):
                self.proposal_acceptances += 1
            return state

    class InstrumentedAdaptiveParallelTemperingSampler(adaptive_tempering):
        """Retain swap, adapted-temperature, and replica-position histories."""

        def initialize(self, problem: Any, x0: Any) -> None:
            super().initialize(problem, x0)
            chain_count = len(self.samplers)
            self.swap_history: list[list[bool]] = []
            self.beta_history: list[np.ndarray] = [np.array(self.betas, copy=True)]
            self.replica_labels = np.arange(chain_count, dtype=int)
            self.replica_position_history: list[np.ndarray] = [
                np.arange(chain_count, dtype=int)
            ]

        def swap_samples(self) -> Sequence[bool]:
            swapped = list(super().swap_samples())
            # pyPESTO attempts adjacent swaps from the hottest edge downwards.
            # Replaying accepted swaps in that order preserves replica identity.
            for edge in reversed(range(len(swapped))):
                if swapped[edge]:
                    self.replica_labels[edge], self.replica_labels[edge + 1] = (
                        self.replica_labels[edge + 1],
                        self.replica_labels[edge],
                    )
            positions = np.empty(len(self.replica_labels), dtype=int)
            for position, label in enumerate(self.replica_labels):
                positions[label] = position
            self.swap_history.append(swapped)
            self.replica_position_history.append(positions)
            return swapped

        def adjust_betas(self, i_sample: int, swapped: Sequence[bool]) -> None:
            super().adjust_betas(i_sample, swapped)
            self.beta_history.append(np.array(self.betas, copy=True))

    return (
        InstrumentedAdaptiveMetropolisSampler,
        InstrumentedAdaptiveParallelTemperingSampler,
    )


def _round_trip_counts(position_history: np.ndarray) -> tuple[int, ...]:
    """Count completed cold-to-hot-to-cold trips for every replica."""
    positions = np.asarray(position_history, dtype=int)
    if positions.ndim != 2 or positions.shape[1] < 2 or positions.shape[0] < 1:
        raise RuntimeError("tempered replica-position history has invalid dimensions")
    expected = np.arange(positions.shape[1], dtype=int)
    if not np.all(np.sort(positions, axis=1) == expected):
        raise RuntimeError(
            "tempered replica-position history is not a permutation at every step"
        )

    hottest = positions.shape[1] - 1
    counts: list[int] = []
    for replica in range(positions.shape[1]):
        phase = "seek_cold"
        count = 0
        for position in positions[:, replica]:
            if phase == "seek_cold" and position == 0:
                phase = "seek_hot"
            elif phase == "seek_hot" and position == hottest:
                phase = "return_cold"
            elif phase == "return_cold" and position == 0:
                count += 1
                phase = "seek_hot"
        counts.append(count)
    return tuple(counts)


def _json_vector(values: object) -> str:
    """Serialize one numeric vector as strict compact JSON metadata."""
    array = np.asarray(values)
    if array.ndim != 1:
        raise RuntimeError("tempering metadata vectors must be one-dimensional")
    if not np.issubdtype(array.dtype, np.number):
        raise RuntimeError("tempering metadata vectors must be numeric")
    if not np.all(np.isfinite(array.astype(float))):
        raise RuntimeError("tempering metadata vectors must contain finite values")
    return json.dumps(array.tolist(), separators=(",", ":"), allow_nan=False)


def _tempering_statistics(sampler: Any) -> dict[str, str | int | float]:
    """Validate and summarize the instrumented pyPESTO ensemble histories."""
    betas = np.asarray(sampler.beta_history, dtype=float)
    swaps = np.asarray(sampler.swap_history, dtype=bool)
    positions = np.asarray(sampler.replica_position_history, dtype=int)
    temperature_count = len(sampler.samplers)
    if (
        betas.ndim != 2
        or betas.shape[1] != temperature_count
        or swaps.ndim != 2
        or swaps.shape[1] != temperature_count - 1
        or positions.shape != betas.shape
        or len(betas) != len(swaps) + 1
    ):
        raise RuntimeError("pyPESTO returned inconsistent tempering histories")
    if not np.all(np.isfinite(betas)) or np.any(betas <= 0.0):
        raise RuntimeError("pyPESTO returned invalid inverse temperatures")

    round_trips = _round_trip_counts(positions)
    edge_acceptance = np.mean(swaps, axis=0)
    proposal_attempts = np.asarray(
        [int(internal.proposal_attempts) for internal in sampler.samplers],
        dtype=int,
    )
    proposal_acceptances = np.asarray(
        [int(internal.proposal_acceptances) for internal in sampler.samplers],
        dtype=int,
    )
    if (
        np.any(proposal_attempts <= 0)
        or np.any(proposal_acceptances < 0)
        or np.any(proposal_acceptances > proposal_attempts)
    ):
        raise RuntimeError("pyPESTO returned invalid proposal counters")
    proposal_rates = proposal_acceptances / proposal_attempts
    cold_visits = np.sum(positions == 0, axis=0)
    hot_visits = np.sum(positions == temperature_count - 1, axis=0)
    initial_temperatures = 1.0 / betas[0]
    final_temperatures = 1.0 / betas[-1]

    return {
        "tempering_diagnostics_format_version": 1,
        "initial_temperatures_json": _json_vector(initial_temperatures),
        "final_temperatures_json": _json_vector(final_temperatures),
        "swap_attempts_per_edge": int(len(swaps)),
        "swap_acceptance_rate_by_edge_json": _json_vector(edge_acceptance),
        "minimum_swap_acceptance_rate": float(np.min(edge_acceptance)),
        "mean_swap_acceptance_rate": float(np.mean(edge_acceptance)),
        "round_trips_by_replica_json": _json_vector(round_trips),
        "round_trips_total": int(sum(round_trips)),
        "cold_visits_by_replica_json": _json_vector(cold_visits),
        "hot_visits_by_replica_json": _json_vector(hot_visits),
        "proposal_attempts_by_temperature_json": _json_vector(proposal_attempts),
        "proposal_acceptances_by_temperature_json": _json_vector(proposal_acceptances),
        "proposal_acceptance_rate_by_temperature_json": _json_vector(proposal_rates),
    }


def _fallback_master_seed(seed: int) -> int:
    """Derive a replayable stream distinct from every ordinary MH phase."""
    sequence = np.random.SeedSequence([seed, 0x54454D50, 0x45524544])
    return int(sequence.generate_state(1, dtype=np.uint64)[0])


def _fallback_starts(
    primary: MHRunRecord,
) -> tuple[dict[str, float], ...]:
    """Start each tempered ensemble from its ordinary MH terminal state."""
    starts: list[dict[str, float]] = []
    for chain in primary.chains:
        names = chain.samples.get_param_names()
        final = chain.samples.frame.iloc[-1]
        starts.append({name: float(final[name]) for name in names})
    return tuple(starts)


def _initial_covariance(primary: MHRunRecord) -> tuple[np.ndarray, str]:
    """Return a stable adaptive-Metropolis covariance for every temperature."""
    if primary.pilot is not None:
        covariance = np.asarray(primary.pilot.covariance, dtype=float)
        covariance = covariance * primary.pilot.proposal_multiplier**2
        return covariance, "ordinary_mh_pilot"

    matrices = tuple(
        chain.samples.frame[chain.samples.get_param_names()].to_numpy(
            dtype=float,
            copy=True,
        )
        for chain in primary.chains
    )
    covariance = pooled_within_chain_covariance(matrices, relative_ridge=1.0e-6)
    multiplier = automatic_proposal_multiplier(matrices[0].shape[1])
    return covariance * multiplier**2, "ordinary_mh_production"


def _fallback_configs(
    primary: MHRunRecord,
    starts: tuple[dict[str, float], ...],
    fallback: MHTemperedFallbackConfig,
) -> tuple[MHConfig, MHRunConfig]:
    """Build a self-consistent run contract for the cold fallback chains."""
    master_seed = _fallback_master_seed(primary.seed_plan.seed)
    chain_config = replace(
        primary.chain_config,
        nsteps=fallback.samples,
        burn_in=fallback.burn_in,
        thinning=fallback.thinning,
        seed=master_seed,
        initial_params=None,
        proposal_kind="componentwise",
        componentwise_source="bounds",
        proposal_scales=None,
        proposal_covariance=None,
        proposal_multiplier=1.0,
        proposal_coordinates="physical",
        step_size_multipliers=None,
        step_size_probabilities=None,
        record_trajectory=False,
        display_traj=False,
        display_text=False,
    )
    run_config = MHRunConfig(
        chains=len(starts),
        seed=master_seed,
        initialization=MHInitializationConfig(
            strategy="explicit",
            explicit_starts=starts,
        ),
        pilot=MHPilotConfig(enabled=False),
        proposal=MHProposalConfig(),
        diagnostics=primary.run_config.diagnostics,
        tempered_fallback=fallback,
    )
    return chain_config, run_config


def _prepare_target(
    problem: CalibrationProblem,
    chain_config: MHConfig,
) -> tuple[PosteriorTarget, dict[str, Any]]:
    """Build the ordinary-MH posterior and return its resolved identity."""
    if problem.lpm is None:
        raise AssertionError("prepared tempered problem has no LPM")
    prior = Prior(
        option=chain_config.prior_option,
        typ=chain_config.prior_type,
        prior_file=chain_config.prior_file,
    )
    prior.load(problem.lpm)
    likelihood = likelihoods.GaussianIndependent()
    metadata: dict[str, Any] = likelihoods.likelihood_metadata(likelihood)
    metadata.update(prior.resolved_metadata(problem.lpm))
    target = PosteriorTarget(
        problem,
        likelihood=likelihood if chain_config.likelihood else None,
        prior=prior,
    )
    return target, metadata


def _primary_target_metadata(primary: MHRunRecord) -> dict[str, Any]:
    """Extract the posterior-defining metadata frozen by ordinary MH."""
    likelihood_keys = ("likelihood_name", "likelihood_provenance")
    missing = [key for key in likelihood_keys if key not in primary.resolved_metadata]
    if missing:
        raise ValueError(
            f"ordinary MH result is missing resolved likelihood metadata: {missing!r}"
        )
    return {
        key: value
        for key, value in primary.resolved_metadata.items()
        if key in likelihood_keys or key.startswith("prior_")
    }


def _validate_target_metadata(
    resolved: Mapping[str, Any],
    expected: Mapping[str, Any],
) -> None:
    """Reject a fallback whose likelihood or resolved prior has changed."""
    if dict(resolved) != dict(expected):
        raise ValueError(
            "resolved likelihood or prior metadata changed between ordinary MH "
            "and the tempered fallback"
        )


def _parameter_contract(
    problem: CalibrationProblem,
) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Return ordered parameter names and native calibration bounds."""
    if problem.lpm is None:
        raise AssertionError("prepared tempered problem has no LPM")
    names = list(problem.lpm.get_param_names())
    ranges = [problem.lpm.get_calibration_range(name) for name in names]
    lower = np.asarray([bounds[0] for bounds in ranges], dtype=float)
    upper = np.asarray([bounds[1] for bounds in ranges], dtype=float)
    return names, lower, upper


def _retained_cold_trace(trace_x: np.ndarray, config: MHConfig) -> np.ndarray:
    """Drop pyPESTO's initial state and apply the native MH schedule."""
    trace = np.asarray(trace_x, dtype=float)
    if trace.ndim != 3:
        raise RuntimeError(
            f"pyPESTO returned an unexpected tempered trace shape: {trace.shape!r}"
        )
    expected_shape = (trace.shape[0], config.nsteps + 1, trace.shape[-1])
    if trace.shape[0] < 1 or trace.shape != expected_shape:
        raise RuntimeError(
            f"pyPESTO returned an unexpected tempered trace shape: {trace.shape!r}"
        )
    transitions = trace[0, 1:, :]
    retained = transitions[
        np.fromiter(
            (config.should_retain(index) for index in range(config.nsteps)),
            dtype=bool,
            count=config.nsteps,
        )
    ]
    if len(retained) != config.retained_sample_count():
        raise RuntimeError("tempered cold trace does not match the retained schedule")
    return retained


def _sample_table(
    problem: CalibrationProblem,
    target: PosteriorTarget,
    retained: np.ndarray,
    chain_config: MHConfig,
) -> LpmSampleTable:
    """Materialize cold states in the canonical PyAges sample-table schema."""
    if problem.lpm is None:
        raise AssertionError("prepared tempered problem has no LPM")
    names = list(problem.lpm.get_param_names())
    concentration_names = list(problem.observations.observation_keys())
    rows: list[list[float]] = []
    for values in retained:
        evaluation = target.evaluate_sampler_prepared(values.tolist())
        if not evaluation.within_calibration_ranges:
            raise RuntimeError("pyPESTO returned an out-of-range cold state")
        concentrations = list(evaluation.concentrations)
        deviance = evaluation.deviance if chain_config.likelihood else 0.0
        if deviance is None:
            raise RuntimeError("tempered likelihood did not provide its deviance")
        rows.append(
            values.tolist()
            + [normalized_residual_norm(deviance, len(concentrations))]
            + concentrations
            + [1.0]
        )
    columns = names + ["obj_function"] + concentration_names + ["param_in_bounds"]
    samples = LpmSampleTable(deepcopy(problem.lpm), c_names=concentration_names)
    samples.replace_frame(pd.DataFrame(rows, columns=pd.Index(columns)))
    if chain_config.derive_moments:
        samples.add_moments()
    return samples


def _objective_evaluations_by_temperature(sampler: Any) -> tuple[int, ...]:
    """Return evaluations made by each independently copied objective."""
    counts: list[int] = []
    for internal in sampler.samplers:
        objective = internal.problem.objective.fun
        if not isinstance(objective, _NegativeLogPosterior):
            raise RuntimeError("pyPESTO replaced the registered PyAges objective")
        counts.append(objective.evaluations)
    return tuple(counts)


def _run_ensemble(
    *,
    pypesto: Any,
    sample_module: Any,
    problem: CalibrationProblem,
    target: PosteriorTarget,
    start: Mapping[str, float],
    seed: int,
    covariance: np.ndarray,
    chain_config: MHConfig,
    fallback: MHTemperedFallbackConfig,
    chain_id: int,
) -> MHChainResult:
    """Run one tempered ensemble and retain only its temperature-one chain."""
    names, lower, upper = _parameter_contract(problem)
    start_array = np.asarray([start[name] for name in names], dtype=float)
    budget = _FailureBudget(chain_config.max_convolution_error_rejections)
    adapter = _NegativeLogPosterior(target, budget)
    pesto_problem = pypesto.Problem(
        objective=pypesto.Objective(fun=adapter, x_names=names),
        lb=lower,
        ub=upper,
        x_names=names,
        copy_objective=False,
    )
    internal_class, tempering_class = _instrumented_sampler_classes(sample_module)
    internal = internal_class(options={"cov0": covariance, "show_progress": False})
    sampler = tempering_class(
        internal_sampler=internal,
        n_chains=fallback.temperatures,
        options={
            "max_temp": fallback.max_temperature,
            "show_progress": False,
            "warm_start_parallel_chains": 1.0,
        },
    )
    initial = [np.array(start_array, copy=True) for _ in range(fallback.temperatures)]
    legacy_seed = seed % _UINT32_MODULUS
    started = perf_counter()
    with _LEGACY_NUMPY_RNG_LOCK:
        random_state = np.random.get_state()
        try:
            np.random.seed(legacy_seed)
            sampler.initialize(pesto_problem, initial)
            sampler.sample(fallback.samples)
        finally:
            np.random.set_state(random_state)
    runtime_seconds = perf_counter() - started

    result = sampler.get_samples()
    trace_x = np.asarray(result.trace_x, dtype=float)
    retained = _retained_cold_trace(trace_x, chain_config)
    samples = _sample_table(problem, target, retained, chain_config)
    changed = np.any(np.diff(trace_x[0], axis=0) != 0.0, axis=1)
    state_change_rate = float(np.mean(changed))
    backend_evaluations = _objective_evaluations_by_temperature(sampler)
    target_evaluations = sum(backend_evaluations) + len(retained)
    statistics = _tempering_statistics(sampler)
    statistics.update(
        {
            "backend_target_evaluations_by_temperature_json": _json_vector(
                backend_evaluations
            ),
            "cold_materialization_target_evaluations": len(retained),
        }
    )
    return MHChainResult(
        chain_id=chain_id,
        seed=seed,
        initial_params=start,
        samples=samples,
        acceptance_rate=state_change_rate,
        runtime_seconds=runtime_seconds,
        convolution_error_rejections=budget.count,
        target_evaluations=target_evaluations,
        proposal_statistics={
            "sampler": "pypesto_adaptive_parallel_tempering",
            "temperature_count": fallback.temperatures,
            "max_temperature": fallback.max_temperature,
            "cold_state_change_rate": state_change_rate,
            "legacy_numpy_seed": legacy_seed,
            **statistics,
        },
    )


def run_tempered_fallback(
    primary: MHRunRecord,
    problem_factory: _ProblemFactory,
) -> MHRunRecord:
    """Run pyPESTO only for an enabled, failed ordinary MH record."""
    if not isinstance(primary, MHRunRecord):
        raise TypeError("primary must be an MHRunRecord")
    fallback = primary.run_config.tempered_fallback
    if not fallback.enabled:
        raise ValueError("tempered fallback is not enabled")
    if primary.qualification_status == "qualified":
        raise ValueError("tempered fallback must not run after qualified ordinary MH")
    if not callable(problem_factory):
        raise TypeError("problem_factory must be callable")

    pypesto, sample_module = _load_pypesto()
    starts = _fallback_starts(primary)
    covariance, covariance_source = _initial_covariance(primary)
    chain_config, run_config = _fallback_configs(primary, starts, fallback)
    seed_plan = build_seed_plan(run_config)
    expected_target_metadata = _primary_target_metadata(primary)
    seen: WeakSet[CalibrationProblem] = WeakSet()
    chains: list[MHChainResult] = []
    for chain_id, (start, seed) in enumerate(
        zip(starts, seed_plan.production_seeds, strict=True),
        start=1,
    ):
        problem = problem_factory("tempered", chain_id)
        if not isinstance(problem, CalibrationProblem):
            raise TypeError("problem_factory must return CalibrationProblem objects")
        problem.ensure_prepared()
        if problem in seen:
            raise ValueError(
                "tempered fallback requires one fresh problem per ensemble"
            )
        seen.add(problem)
        signature = problem.target_signature()
        if (
            signature.version != primary.target_signature_version
            or signature.sha256 != primary.target_sha256
        ):
            raise ValueError(
                "tempered fallback problem differs from the ordinary MH target"
            )
        target, resolved_target_metadata = _prepare_target(problem, chain_config)
        _validate_target_metadata(
            resolved_target_metadata,
            expected_target_metadata,
        )
        chains.append(
            _run_ensemble(
                pypesto=pypesto,
                sample_module=sample_module,
                problem=problem,
                target=target,
                start=start,
                seed=seed,
                covariance=covariance,
                chain_config=chain_config,
                fallback=fallback,
                chain_id=chain_id,
            )
        )

    chain_tuple = tuple(chains)
    diagnostics, status, message = mcmc_diagnostic_outcome(
        chain_tuple,
        run_config.diagnostics,
    )
    metadata = dict(primary.resolved_metadata)
    metadata.update(
        {
            "fallback_trigger": primary.qualification_status,
            "fallback_primary_method": primary.method,
            "tempering_backend": "pypesto",
            "tempering_backend_version": str(pypesto.__version__),
            "tempering_covariance_source": covariance_source,
            "tempering_temperature_count": fallback.temperatures,
            "tempering_max_temperature": fallback.max_temperature,
        }
    )
    return MHRunRecord(
        chain_config=chain_config,
        run_config=run_config,
        chains=chain_tuple,
        pilot=None,
        diagnostics=diagnostics,
        qualification_status=status,
        seed_plan=seed_plan,
        target_signature_version=primary.target_signature_version,
        target_sha256=primary.target_sha256,
        diagnostics_message=message,
        resolved_metadata=metadata,
        method="Adaptive_Parallel_Tempering",
    )


__all__ = ["run_tempered_fallback"]
