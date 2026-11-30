# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Structural typing contracts for independent calibration algorithms."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from pyages.calibration.problem import CalibrationProblem
    from pyages.lpm.samples.table import LpmSampleTable


class CalibrationAlgorithm(Protocol):
    """Operations required by calibration orchestration and output services."""

    method: str
    runtime_seconds: float

    @property
    def problem(self) -> CalibrationProblem:
        """Return the problem bound during ``run``."""
        ...

    def run(self, problem: CalibrationProblem) -> LpmSampleTable:
        """Execute the algorithm against a prepared problem."""
        ...

    def configuration_metadata(self) -> Mapping[str, Any]:
        """Describe the effective algorithm configuration without writing it."""
        ...

    def result_metadata(self) -> Mapping[str, Any]:
        """Describe scalar run diagnostics without writing them."""
        ...


__all__ = ["CalibrationAlgorithm"]
