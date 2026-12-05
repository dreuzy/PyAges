# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validated protocol for the multi-distribution integration study."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentConfig:
    """Complete design of one accuracy and repeated-cost campaign."""

    observation_date: float = 2010.0
    fixed_grid_intervals: tuple[int, ...] = (
        200,
        500,
        1_000,
        2_500,
        5_000,
        10_000,
        25_000,
        50_000,
        100_000,
        250_000,
        500_000,
    )
    target_relative_errors: tuple[float, ...] = (1.0e-2, 1.0e-3)
    phase_count: int = 7
    adaptive_relative_tolerance: float = 1.0e-9
    adaptive_absolute_tolerance: float = 1.0e-10
    adaptive_tail_probability: float = 1.0e-8
    timing_repeat: int = 3
    timing_proposal_count: int = 7
    timing_minimum_seconds: float = 0.05
    timing_maximum_batches: int = 20
    large_gain_ratio: float = 10.0
    very_large_gain_ratio: float = 100.0
    adaptive_significant_ratio: float = 2.0
    figure_dpi: int = 300
    case_ids: tuple[str, ...] = ()

    @classmethod
    def quick(cls) -> ExperimentConfig:
        """Return a small wiring check that is not scientific evidence."""

        return cls(
            fixed_grid_intervals=(200, 1_000, 5_000),
            target_relative_errors=(1.0e-2,),
            phase_count=3,
            timing_repeat=1,
            timing_proposal_count=2,
            timing_minimum_seconds=0.0,
            timing_maximum_batches=1,
            figure_dpi=90,
            case_ids=(
                "exp_narrow_origin",
                "exp_shifted_narrow",
                "ig_narrow_internal",
                "uniform_narrow_moving",
                "beta_bounded_u_shaped",
                "lomax_heavy_tail",
            ),
        )

    def validate(self) -> None:
        """Reject configurations that cannot support the stated comparisons."""

        self._validate_grid_design()
        self._validate_timing_design()
        self._validate_numerical_thresholds()

    def _validate_grid_design(self) -> None:
        """Validate fixed-grid sizes, error targets, and phase count."""

        intervals = self.fixed_grid_intervals
        if not intervals or any(value < 10 for value in intervals):
            raise ValueError("fixed-grid interval counts must be at least 10")
        if tuple(sorted(set(intervals))) != intervals:
            raise ValueError("fixed-grid interval counts must be unique and increasing")
        if not self.target_relative_errors or any(
            value <= 0.0 for value in self.target_relative_errors
        ):
            raise ValueError("target relative errors must be positive")
        if self.phase_count < 1:
            raise ValueError("phase_count must be positive")

    def _validate_timing_design(self) -> None:
        """Validate repeated-cost timing controls."""

        if self.timing_repeat < 1 or self.timing_proposal_count < 1:
            raise ValueError("timing counts must be positive")
        if self.timing_minimum_seconds < 0.0 or self.timing_maximum_batches < 1:
            raise ValueError("timing duration controls are invalid")

    def _validate_numerical_thresholds(self) -> None:
        """Validate adaptive-integration and gain thresholds."""

        if self.adaptive_relative_tolerance <= 0.0:
            raise ValueError("adaptive relative tolerance must be positive")
        if self.adaptive_absolute_tolerance <= 0.0:
            raise ValueError("adaptive absolute tolerance must be positive")
        if not 0.0 < self.adaptive_tail_probability < 0.5:
            raise ValueError("adaptive tail probability must lie in (0, 0.5)")
        if not (1.0 < self.large_gain_ratio < self.very_large_gain_ratio):
            raise ValueError("gain thresholds must be ordered above one")
        if self.adaptive_significant_ratio <= 1.0:
            raise ValueError("adaptive gain threshold must be greater than one")
