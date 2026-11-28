# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file exposes preparation, explicit objective/likelihood definitions,
# posterior targets, and deterministic inversion as the calibration API.

"""Public preparation, scoring, posterior-target, and inversion API."""

from __future__ import annotations

from pyages.calibration.inversion import (
    InversionAttempt,
    InversionResult,
    ResidualRecord,
    invert_lpm,
)
from pyages.calibration.likelihood import (
    GaussianIndependent,
    LikelihoodEvaluation,
    LikelihoodSpec,
)
from pyages.calibration.objective import ObjectiveSpec
from pyages.calibration.posterior import PosteriorEvaluation, PosteriorTarget
from pyages.calibration.problem import CalibrationProblem

__all__ = [
    "CalibrationProblem",
    "GaussianIndependent",
    "InversionAttempt",
    "InversionResult",
    "LikelihoodEvaluation",
    "LikelihoodSpec",
    "ObjectiveSpec",
    "PosteriorEvaluation",
    "PosteriorTarget",
    "ResidualRecord",
    "invert_lpm",
]
