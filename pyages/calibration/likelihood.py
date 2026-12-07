# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Explicit observation-likelihood contracts for calibration targets.

Likelihoods score prepared forward-model predictions.  They do not run an
optimizer or sampler, inspect LPM calibration ranges, evaluate parameter
priors, or reinterpret a deterministic :class:`ObjectiveSpec`.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, cast, runtime_checkable

import numpy as np
import numpy.typing as npt


@dataclass(frozen=True, slots=True)
class LikelihoodEvaluation:
    """One likelihood evaluation and its optional observation decomposition.

    ``log_likelihood`` is the normalized probability-model value.
    ``log_target`` is the value intended for a proportional posterior target;
    it may omit constants that are independent of calibrated parameters.  The
    two observation-level tuples are available only when the probability model
    factorizes by observation.

    ``deviance`` is an optional family-specific fit diagnostic.  For
    :class:`GaussianIndependent` it is the historical chi-square statistic.
    """

    log_likelihood: float
    log_target: float
    log_likelihood_contributions: tuple[float, ...] | None
    log_target_contributions: tuple[float, ...] | None
    deviance: float | None = None


type PreparedLikelihoodEvaluator = Callable[[npt.ArrayLike], LikelihoodEvaluation]
type PreparedLikelihoodTargetEvaluator = Callable[
    [npt.ArrayLike], tuple[float, float | None]
]


@runtime_checkable
class LikelihoodSpec(Protocol):
    """Structural contract for an explicit observation likelihood.

    Implementations receive observations, forward predictions, and the
    prepared one-sigma observation errors in the same canonical order.  A
    likelihood must declare whether observation-level contributions exist and
    return JSON-compatible provenance describing its parameterization.
    """

    @property
    def name(self) -> str:
        """Return a stable serialized likelihood identifier."""
        ...

    @property
    def supports_observation_contributions(self) -> bool:
        """Whether this likelihood factorizes into observation terms."""
        ...

    def evaluate_log_likelihood(
        self,
        observed: npt.ArrayLike,
        modeled: npt.ArrayLike,
        errors: npt.ArrayLike,
    ) -> LikelihoodEvaluation:
        """Evaluate the total log likelihood and available contributions."""
        ...

    def to_dict(self) -> dict[str, object]:
        """Return a detached JSON-compatible provenance mapping."""
        ...


def likelihood_metadata(likelihood: LikelihoodSpec) -> dict[str, str]:
    """Return the canonical scalar metadata for one likelihood contract."""
    if not isinstance(likelihood, LikelihoodSpec):
        raise TypeError("likelihood must implement LikelihoodSpec")
    return {
        "likelihood_name": likelihood.name,
        "likelihood_provenance": json.dumps(
            likelihood.to_dict(),
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ),
    }


def _validated_observation_arrays(
    observed: npt.ArrayLike,
    modeled: npt.ArrayLike,
    errors: npt.ArrayLike,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return finite, equal-shaped observation vectors with positive errors."""
    observed_array = np.asarray(observed, dtype=float)
    modeled_array = np.asarray(modeled, dtype=float)
    error_array = np.asarray(errors, dtype=float)
    if error_array.shape == () and observed_array.shape != ():
        error_array = np.full_like(observed_array, float(error_array))
    if not (observed_array.shape == modeled_array.shape == error_array.shape):
        raise ValueError(
            "observed, modeled, and errors must have the same shape "
            f"(got observed={observed_array.shape}, "
            f"modeled={modeled_array.shape}, errors={error_array.shape})"
        )
    if observed_array.ndim != 1:
        raise ValueError(
            "Likelihood inputs must be one-dimensional "
            f"(got shape {observed_array.shape})"
        )
    if observed_array.size == 0:
        raise ValueError("Likelihood inputs must contain at least one observation")
    if not (
        np.all(np.isfinite(observed_array))
        and np.all(np.isfinite(modeled_array))
        and np.all(np.isfinite(error_array))
    ):
        raise ValueError("Likelihood inputs must contain only finite values")
    if np.any(error_array <= 0.0):
        raise ValueError("Observation errors must be strictly positive")
    return observed_array, modeled_array, error_array


def _gaussian_evaluation(
    observed_array: np.ndarray,
    modeled_array: np.ndarray,
    error_array: np.ndarray,
    normalization: np.ndarray,
) -> LikelihoodEvaluation:
    """Evaluate Gaussian terms from already validated fixed observations."""
    squared_standardized = np.square((modeled_array - observed_array) / error_array)
    chi_square = float(np.sum(squared_standardized))
    # Preserve the historical order of operations for exact target
    # compatibility: first sum chi-square, then multiply the scalar by -1/2.
    log_target = -0.5 * chi_square
    target_contributions_array = -0.5 * squared_standardized
    likelihood_contributions_array = target_contributions_array + normalization
    return LikelihoodEvaluation(
        log_likelihood=float(np.sum(likelihood_contributions_array)),
        log_target=log_target,
        log_likelihood_contributions=tuple(
            float(value) for value in likelihood_contributions_array
        ),
        log_target_contributions=tuple(
            float(value) for value in target_contributions_array
        ),
        deviance=chi_square,
    )


def _prepare_gaussian_observations(
    observed: npt.ArrayLike,
    errors: npt.ArrayLike,
) -> tuple[np.ndarray, np.ndarray]:
    """Validate, detach, and freeze fixed Gaussian observation arrays."""
    observed_array, _modeled, error_array = _validated_observation_arrays(
        observed,
        observed,
        errors,
    )
    observed_array = np.array(observed_array, dtype=float, copy=True)
    error_array = np.array(error_array, dtype=float, copy=True)
    observed_array.setflags(write=False)
    error_array.setflags(write=False)
    return observed_array, error_array


def _validate_prepared_modeled(
    modeled: npt.ArrayLike,
    observation_shape: tuple[int, ...],
) -> np.ndarray:
    """Validate modeled values against one prepared observation shape."""
    modeled_array = np.asarray(modeled, dtype=float)
    if modeled_array.shape != observation_shape:
        raise ValueError(
            "modeled values must match the prepared observation shape "
            f"{observation_shape} (got {modeled_array.shape})"
        )
    if not np.all(np.isfinite(modeled_array)):
        raise ValueError("Likelihood inputs must contain only finite values")
    return modeled_array


def prepare_likelihood_evaluator(
    likelihood: LikelihoodSpec,
    observed: npt.ArrayLike,
    errors: npt.ArrayLike,
) -> PreparedLikelihoodEvaluator:
    """Bind fixed observations once, using an optional optimized preparation.

    Third-party likelihoods remain compatible without implementing
    ``prepare``; their ordinary evaluator is then called with detached fixed
    arrays. A likelihood may expose ``prepare(observed, errors)`` returning a
    one-argument callable to precompute parameter-independent constants.
    """
    prepare = getattr(likelihood, "prepare", None)
    if callable(prepare):
        evaluator = prepare(observed, errors)
        if not callable(evaluator):
            raise TypeError("likelihood.prepare() must return a callable")
        return cast(PreparedLikelihoodEvaluator, evaluator)
    observed_array = np.array(observed, dtype=float, copy=True)
    error_array = np.array(errors, dtype=float, copy=True)

    def evaluate(modeled: npt.ArrayLike) -> LikelihoodEvaluation:
        return likelihood.evaluate_log_likelihood(
            observed_array,
            modeled,
            error_array,
        )

    return evaluate


@dataclass(frozen=True, slots=True)
class GaussianIndependent:
    r"""Known, independent Gaussian observation errors.

    Observation :math:`i` has mean equal to the forward prediction and known
    standard deviation equal to its prepared observation error.  The complete
    log likelihood includes ``-log(sigma_i * sqrt(2*pi))``.  ``log_target``
    deliberately omits those parameter-independent normalization terms and is
    therefore exactly the historical PyAges target ``-chi_square / 2``.
    """

    @property
    def name(self) -> str:
        """Return the stable family identifier."""
        return "gaussian_independent"

    @property
    def supports_observation_contributions(self) -> bool:
        """Return true because independence gives an exact decomposition."""
        return True

    def evaluate_log_likelihood(
        self,
        observed: npt.ArrayLike,
        modeled: npt.ArrayLike,
        errors: npt.ArrayLike,
    ) -> LikelihoodEvaluation:
        """Evaluate normalized Gaussian log likelihood and historical kernel."""
        observed_array, modeled_array, error_array = _validated_observation_arrays(
            observed,
            modeled,
            errors,
        )
        normalization = -np.log(error_array) - 0.5 * math.log(2.0 * math.pi)
        return _gaussian_evaluation(
            observed_array,
            modeled_array,
            error_array,
            normalization,
        )

    def prepare(
        self,
        observed: npt.ArrayLike,
        errors: npt.ArrayLike,
    ) -> PreparedLikelihoodEvaluator:
        """Bind observations, errors, and normalization for a target loop."""
        observed_array, error_array = _prepare_gaussian_observations(
            observed,
            errors,
        )
        normalization = -np.log(error_array) - 0.5 * math.log(2.0 * math.pi)
        normalization.setflags(write=False)

        def evaluate(modeled: npt.ArrayLike) -> LikelihoodEvaluation:
            modeled_array = _validate_prepared_modeled(
                modeled,
                observed_array.shape,
            )
            return _gaussian_evaluation(
                observed_array,
                modeled_array,
                error_array,
                normalization,
            )

        return evaluate

    def prepare_target(
        self,
        observed: npt.ArrayLike,
        errors: npt.ArrayLike,
    ) -> PreparedLikelihoodTargetEvaluator:
        """Bind only the Gaussian target and deviance needed by a sampler."""
        observed_array, error_array = _prepare_gaussian_observations(
            observed,
            errors,
        )

        def evaluate(modeled: npt.ArrayLike) -> tuple[float, float]:
            modeled_array = _validate_prepared_modeled(
                modeled,
                observed_array.shape,
            )
            squared_standardized = np.square(
                (modeled_array - observed_array) / error_array
            )
            chi_square = float(np.sum(squared_standardized))
            return -0.5 * chi_square, chi_square

        return evaluate

    def to_dict(self) -> dict[str, object]:
        """Return the JSON-compatible probability-model provenance."""
        return {
            "name": self.name,
            "family": "gaussian",
            "independence": "observationwise",
            "parameters": {
                "mean": "forward_model_prediction",
                "standard_deviation": "prepared_observation_error",
            },
            "target_normalization": "omit_parameter_independent_constants",
            "supports_observation_contributions": True,
        }


__all__ = [
    "GaussianIndependent",
    "LikelihoodEvaluation",
    "LikelihoodSpec",
    "likelihood_metadata",
]
