# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Posterior targets composed independently of any sampling algorithm."""

from __future__ import annotations

import math
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np
import numpy.typing as npt

import pyages.calibration.likelihood as likelihoods

_DEFAULT_LIKELIHOOD = likelihoods.GaussianIndependent()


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


class PosteriorTarget:
    """Compose calibration ranges, a likelihood, and an existing prior.

    The target owns a private copy of the prepared problem's LPM.  Candidate
    evaluation may therefore run the forward model without mutating the model
    state committed by an optimizer or sampler.  This class has no dependency
    on Metropolis--Hastings, proposals, random generators, or chain storage.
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

    def evaluate(
        self,
        params: list[float],
        observed: npt.ArrayLike | None = None,
        errors: npt.ArrayLike | None = None,
    ) -> PosteriorEvaluation:
        """Evaluate one parameter vector without sampler-specific behavior."""
        if self._candidate_lpm.param_within_calibration_range_array(params) is False:
            return PosteriorEvaluation(
                log_posterior=-math.inf,
                log_prior=None,
                likelihood=None,
                concentrations=(),
                within_calibration_ranges=False,
            )

        observed_values, observed_errors = self._observation_arrays(observed, errors)
        log_posterior = 0.0
        likelihood_evaluation: likelihoods.LikelihoodEvaluation | None = None
        if self._likelihood is not None:
            concentrations = self._problem.predict_for_lpm(
                self._candidate_lpm,
                params,
            )
            likelihood_evaluation = self._likelihood.evaluate_log_likelihood(
                observed_values,
                concentrations,
                observed_errors,
            )
            log_posterior += likelihood_evaluation.log_target
        else:
            # A prior-only target still synchronizes its private model so the
            # existing prior sees the same parameter names and state.
            self._candidate_lpm.set_param_from_array(params)
            observation_count = int(np.asarray(observed_values).size)
            concentrations = [math.nan] * observation_count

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


__all__ = ["PosteriorEvaluation", "PosteriorTarget"]
