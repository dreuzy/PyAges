# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Focused setup helpers for white-box Metropolis--Hastings contracts."""

from __future__ import annotations

from typing import Any

from pyages.calibration.methods.mh import MetropolisHastings
from pyages.calibration.posterior import PosteriorTarget


def bind_posterior_target(
    sampler: MetropolisHastings,
    problem: Any,
    *,
    prior: Any | None = None,
    likelihood: bool | None = None,
) -> PosteriorTarget:
    """Bind a problem and install the same posterior target as production.

    Low-level sampler tests intentionally exercise private transition methods.
    Centralizing their target construction keeps those tests coupled to one
    explicit test seam instead of reproducing production setup in every file.
    """
    sampler._binding.bind(problem)  # noqa: SLF001
    likelihood_enabled = sampler.config.likelihood if likelihood is None else likelihood
    target = PosteriorTarget(
        problem,
        likelihood=sampler.likelihood_spec if likelihood_enabled else None,
        prior=sampler.prior if prior is None else prior,
    )
    sampler._target = target  # noqa: SLF001
    return target


__all__ = ["bind_posterior_target"]
