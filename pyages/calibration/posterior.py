# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Posterior targets composed independently of any sampling algorithm."""

from __future__ import annotations

import math
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Protocol, cast

import numpy as np
import numpy.typing as npt

import pyages.calibration.likelihood as likelihoods

_DEFAULT_LIKELIHOOD = likelihoods.GaussianIndependent()
type _PreparedPredictor = Callable[[Any, npt.ArrayLike], list[float]]
type _PreparedCurrentPredictor = Callable[[Any], list[float]]
type _PreparedParameterSetter = Callable[[npt.ArrayLike], bool]
type _PreparedLikelihoodTarget = Callable[[npt.ArrayLike], tuple[float, float | None]]


class _PriorSpec(Protocol):
    """Operations required from the existing factorized calibration prior."""

    option: bool

    def log_evaluate(self, lpm: Any, params: list[float]) -> float:
        """Return the log prior density for one parameter vector."""
        ...


@dataclass(frozen=True, slots=True)
class PosteriorEvaluation:
    """Complete result of one bounded posterior-target evaluation."""

    log_posterior: float
    log_prior: float | None
    likelihood: likelihoods.LikelihoodEvaluation | None
    concentrations: tuple[float, ...]
    within_calibration_ranges: bool

    @property
    def log_likelihood(self) -> float | None:
        """Return the normalized total log likelihood when enabled."""
        return None if self.likelihood is None else self.likelihood.log_likelihood

    @property
    def log_likelihood_contributions(self) -> tuple[float, ...] | None:
        """Return observation terms when the likelihood can provide them."""
        if self.likelihood is None:
            return None
        return self.likelihood.log_likelihood_contributions


@dataclass(frozen=True, slots=True)
class _PosteriorSummary:
    """Minimal posterior result consumed inside the sampler loop."""

    log_posterior: float
    deviance: float | None
    concentrations: tuple[float, ...]
    within_calibration_ranges: bool


class PosteriorTarget:
    """Compose calibration ranges, a likelihood, and an existing prior.

    The target owns a private copy of the prepared problem's LPM.  Candidate
    evaluation may therefore run the forward model without mutating the model
    state committed by an optimizer or sampler. ``evaluate_prepared()`` also
    reuses the observation snapshot and likelihood constants bound at
    construction; ordinary ``evaluate()`` retains the independently checked
    public path. This class has no dependency on Metropolis--Hastings,
    proposals, random generators, or chain storage.
    """

    def __init__(
        self,
        problem: Any,
        *,
        likelihood: likelihoods.LikelihoodSpec | None = _DEFAULT_LIKELIHOOD,
        prior: _PriorSpec | None = None,
    ) -> None:
        """Create a detached target for one prepared calibration problem."""
        problem.ensure_prepared()
        if problem.lpm is None:
            raise RuntimeError("A prepared calibration problem must expose an LPM")
        if likelihood is not None and not isinstance(
            likelihood, likelihoods.LikelihoodSpec
        ):
            raise TypeError("likelihood must implement LikelihoodSpec or be None")
        self._problem = problem
        self._likelihood = likelihood
        self._prior = prior
        self._candidate_lpm = deepcopy(problem.lpm)
        parameter_setter = getattr(
            self._candidate_lpm,
            "_set_param_from_array_if_within_calibration_range",
            None,
        )
        self._prepared_parameter_setter = cast(
            _PreparedParameterSetter | None,
            parameter_setter if callable(parameter_setter) else None,
        )
        if likelihood is None:
            self._prepared_observed = np.empty(0, dtype=float)
            self._prepared_errors = np.empty(0, dtype=float)
            self._prepared_likelihood = None
            self._prepared_likelihood_target = None
        else:
            observation_arrays = getattr(problem, "prepared_observation_arrays", None)
            if callable(observation_arrays):
                observed, errors = cast(
                    tuple[npt.ArrayLike, npt.ArrayLike],
                    observation_arrays(),
                )
                self._prepared_observed = np.array(observed, dtype=float, copy=True)
                self._prepared_errors = np.array(errors, dtype=float, copy=True)
                self._prepared_likelihood = likelihoods.prepare_likelihood_evaluator(
                    likelihood,
                    self._prepared_observed,
                    self._prepared_errors,
                )
                prepare_target = getattr(likelihood, "prepare_target", None)
                if callable(prepare_target):
                    prepared_target = prepare_target(
                        self._prepared_observed,
                        self._prepared_errors,
                    )
                    if not callable(prepared_target):
                        raise TypeError(
                            "likelihood.prepare_target() must return a callable"
                        )
                    self._prepared_likelihood_target = cast(
                        _PreparedLikelihoodTarget,
                        prepared_target,
                    )
                else:

                    def evaluate_target(
                        concentrations: npt.ArrayLike,
                    ) -> tuple[float, float | None]:
                        assert self._prepared_likelihood is not None
                        evaluation = self._prepared_likelihood(concentrations)
                        return evaluation.log_target, evaluation.deviance

                    self._prepared_likelihood_target = evaluate_target
            else:
                # Lightweight contributor/test problems keep using the checked
                # arrays supplied to evaluate(); production problems expose a
                # stable preparation snapshot and take the optimized route.
                self._prepared_observed = np.empty(0, dtype=float)
                self._prepared_errors = np.empty(0, dtype=float)
                self._prepared_likelihood = None
                self._prepared_likelihood_target = None
        self._prepared_predict: _PreparedPredictor | None = None
        self._prepared_current_predict: _PreparedCurrentPredictor | None = None
        if likelihood is not None:
            prepared_predict = getattr(problem, "_predict_for_lpm_prepared", None)
            self._prepared_predict = cast(
                _PreparedPredictor,
                prepared_predict
                if callable(prepared_predict)
                else problem.predict_for_lpm,
            )
            current_predict = getattr(
                problem, "_predict_for_current_lpm_prepared", None
            )
            if (
                callable(current_predict)
                and self._prepared_parameter_setter is not None
            ):
                self._prepared_current_predict = cast(
                    _PreparedCurrentPredictor,
                    current_predict,
                )

    @property
    def candidate_lpm(self) -> Any:
        """Return the private model used for forward candidate evaluations."""
        return self._candidate_lpm

    @property
    def likelihood_spec(self) -> likelihoods.LikelihoodSpec | None:
        """Return the explicitly configured likelihood, if enabled."""
        return self._likelihood

    def likelihood_provenance(self) -> dict[str, object] | None:
        """Return detached serializable likelihood provenance, if enabled."""
        if self._likelihood is None:
            return None
        return deepcopy(self._likelihood.to_dict())

    @property
    def has_prepared_likelihood(self) -> bool:
        """Whether fixed observation arrays were bound for the hot path."""
        return self._likelihood is None or self._prepared_likelihood is not None

    def _observation_arrays(
        self,
        observed: npt.ArrayLike | None,
        errors: npt.ArrayLike | None,
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Resolve explicit arrays or the prepared problem snapshot."""
        if observed is None and errors is None:
            return self._problem.prepared_observation_arrays()
        if observed is None or errors is None:
            raise ValueError("observed and errors must be supplied together")
        return observed, errors

    def _evaluate(
        self,
        params: list[float],
        observed_values: npt.ArrayLike,
        observed_errors: npt.ArrayLike,
        *,
        prepared: bool,
    ) -> PosteriorEvaluation:
        """Evaluate either the bound hot path or the fully checked public path."""
        within_ranges, concentrations = self._prepare_candidate(
            params,
            observed_values,
            prepared=prepared,
        )
        if not within_ranges:
            return PosteriorEvaluation(
                log_posterior=-math.inf,
                log_prior=None,
                likelihood=None,
                concentrations=(),
                within_calibration_ranges=False,
            )

        log_posterior = 0.0
        likelihood_evaluation: likelihoods.LikelihoodEvaluation | None = None
        if self._likelihood is not None:
            if prepared:
                assert self._prepared_likelihood is not None
                likelihood_evaluation = self._prepared_likelihood(concentrations)
            else:
                likelihood_evaluation = self._likelihood.evaluate_log_likelihood(
                    observed_values,
                    concentrations,
                    observed_errors,
                )
            log_posterior += likelihood_evaluation.log_target

        log_prior = 0.0
        if self._prior is not None and self._prior.option:
            log_prior = self._prior.log_evaluate(self._candidate_lpm, params)
            log_posterior += log_prior
        return PosteriorEvaluation(
            log_posterior=log_posterior,
            log_prior=log_prior,
            likelihood=likelihood_evaluation,
            concentrations=tuple(float(value) for value in concentrations),
            within_calibration_ranges=True,
        )

    def _prepare_candidate(
        self,
        params: list[float],
        observed_values: npt.ArrayLike,
        *,
        prepared: bool,
    ) -> tuple[bool, list[float]]:
        """Check, apply, and optionally predict one private LPM proposal."""
        candidate_is_set = False
        if prepared and self._prepared_parameter_setter is not None:
            if not self._prepared_parameter_setter(params):
                return False, []
            candidate_is_set = True
        elif not self._candidate_lpm.param_within_calibration_range_array(params):
            return False, []

        if self._likelihood is not None:
            if prepared:
                if candidate_is_set and self._prepared_current_predict is not None:
                    concentrations = self._prepared_current_predict(self._candidate_lpm)
                else:
                    assert self._prepared_predict is not None
                    concentrations = self._prepared_predict(self._candidate_lpm, params)
            else:
                concentrations = self._problem.predict_for_lpm(
                    self._candidate_lpm,
                    params,
                )
        else:
            if not candidate_is_set:
                self._candidate_lpm.set_param_from_array(params)
            observation_count = int(np.asarray(observed_values).size)
            concentrations = [math.nan] * observation_count
        return True, concentrations

    def evaluate_sampler_prepared(self, params: list[float]) -> _PosteriorSummary:
        """Evaluate only the totals retained by the prepared sampler loop."""
        if self._likelihood is not None and self._prepared_likelihood_target is None:
            raise RuntimeError(
                "No prepared observation arrays are bound to this target"
            )
        within_ranges, concentrations = self._prepare_candidate(
            params,
            self._prepared_observed,
            prepared=True,
        )
        if not within_ranges:
            return _PosteriorSummary(-math.inf, None, (), False)

        log_posterior = 0.0
        deviance: float | None = None
        if self._prepared_likelihood_target is not None:
            log_target, deviance = self._prepared_likelihood_target(concentrations)
            log_posterior += log_target
        if self._prior is not None and self._prior.option:
            log_posterior += self._prior.log_evaluate(self._candidate_lpm, params)
        return _PosteriorSummary(
            log_posterior=log_posterior,
            deviance=deviance,
            concentrations=tuple(float(value) for value in concentrations),
            within_calibration_ranges=True,
        )

    def evaluate_prepared(self, params: list[float]) -> PosteriorEvaluation:
        """Evaluate against the immutable observations bound at construction."""
        if self._likelihood is not None and self._prepared_likelihood is None:
            raise RuntimeError(
                "No prepared observation arrays are bound to this target"
            )
        return self._evaluate(
            params,
            self._prepared_observed,
            self._prepared_errors,
            prepared=True,
        )

    def evaluate(
        self,
        params: list[float],
        observed: npt.ArrayLike | None = None,
        errors: npt.ArrayLike | None = None,
    ) -> PosteriorEvaluation:
        """Evaluate one parameter vector without sampler-specific behavior."""
        observed_values, observed_errors = self._observation_arrays(observed, errors)
        return self._evaluate(
            params,
            observed_values,
            observed_errors,
            prepared=False,
        )


__all__ = ["PosteriorEvaluation", "PosteriorTarget"]
