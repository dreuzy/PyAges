# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file evaluates proposed parameters on a private model copy, preventing a
# rejected proposal from changing the model state owned by the calibration run.

"""Compatibility adapter from MH to the common posterior target."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

import pyages.calibration.likelihood as likelihoods
from pyages.calibration.posterior import PosteriorTarget


class MHTarget:
    """Preserve the historical MH tuple API over :class:`PosteriorTarget`."""

    def __init__(
        self,
        problem: Any,
        prior: Any,
        *,
        likelihood: bool,
        likelihood_spec: likelihoods.LikelihoodSpec | None = None,
    ) -> None:
        """Create the common target with the historical likelihood switch."""
        self._likelihood = likelihood
        self._likelihood_spec = (
            likelihoods.GaussianIndependent()
            if likelihood_spec is None
            else likelihood_spec
        )
        self._posterior_target = PosteriorTarget(
            problem,
            likelihood=self._likelihood_spec if likelihood else None,
            prior=prior,
        )

    @property
    def candidate_lpm(self) -> Any:
        """Return the private model for diagnostics and invariant tests."""
        return self._posterior_target.candidate_lpm

    @property
    def posterior_target(self) -> PosteriorTarget:
        """Return the sampler-independent target consumed by this adapter."""
        return self._posterior_target

    def likelihood_provenance(self) -> dict[str, object]:
        """Return serializable provenance for the configured likelihood."""
        return self._likelihood_spec.to_dict()

    def evaluate(
        self,
        params: list[float],
        observed: np.ndarray,
        errors: np.ndarray,
    ) -> tuple[float, float, list[float]]:
        """Return log target, chi-square, and modeled concentrations."""
        evaluation = self._posterior_target.evaluate(params, observed, errors)
        if not evaluation.within_calibration_ranges:
            return evaluation.log_posterior, math.inf, []
        if evaluation.likelihood is None:
            chi_square = 0.0
        else:
            if evaluation.likelihood.deviance is None:
                raise RuntimeError(
                    "MH result storage requires a likelihood deviance diagnostic"
                )
            chi_square = evaluation.likelihood.deviance
        return (
            evaluation.log_posterior,
            chi_square,
            list(evaluation.concentrations),
        )


__all__ = ["MHTarget"]
