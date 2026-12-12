# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validated protocol for the shifted-exponential discretization study.

All dates, ages, shifts, scales, and grid spacings are expressed in years.
Counts describe samples or numerical intervals; tolerances and tail
probabilities are dimensionless.  :class:`ExperimentConfig` is immutable so a
run can serialize one unambiguous protocol into ``summary.json`` and
``manifest.json``.

The default configuration is the scientific qualification.  The
:meth:`ExperimentConfig.quick` variant preserves every computational path but
uses smaller sweeps for contract tests; its timings and convergence limits are
not publication evidence.  Call :meth:`ExperimentConfig.validate` before
using a manually constructed configuration.  The public runner does this
automatically.
"""

from __future__ import annotations

from dataclasses import dataclass

SIMPSON_CONVERGENCE_INTERVALS = (
    200,
    300,
    450,
    676,
    1000,
    1500,
    2250,
    3376,
    5000,
    7500,
    11250,
    16876,
    25000,
    37500,
    56250,
    84376,
    125000,
    187500,
    281250,
    421876,
    625000,
    937500,
    1406250,
    2109376,
    3125000,
    4687500,
    5000000,
)


@dataclass(frozen=True)
class ExperimentConfig:
    """Complete numerical design of one benchmark execution.

    The fields form six groups:

    * ``observation_date``, ``shift_*`` and ``scales`` define the scientific
      parameter sweep;
    * ``regular_intervals`` and ``simpson_*`` define the fixed-grid accuracy,
      phase-stress, convergence, and cost experiments;
    * ``affine_*`` define the synthetic case with a closed-form answer;
    * ``adaptive_*`` define the independent Gauss--Kronrod reference;
    * ``timing_*`` and ``pyages_*`` control repeated cost measurements;
    * ``time_curve_*``, ``comparison_campaign_proposals`` and ``figure_dpi``
      control the chronology diagnostic, campaign projection, and rendering.

    ``shift_count`` is used for accuracy sweeps, whereas
    ``timing_shift_count`` is intentionally separate so expensive timing
    experiments can use fewer points.  Composite Simpson interval counts must
    be positive and even.  See ``README.md`` for the field-by-field contract.
    """

    observation_date: float = 2010.0
    shift_min: float = 20.0
    shift_max: float = 25.0
    shift_count: int = 501
    scales: tuple[float, ...] = (0.02, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0)
    figure_focus_scale: float = 0.1
    regular_intervals: tuple[int, ...] = (200, 1000)
    simpson_convergence_intervals: tuple[int, ...] = SIMPSON_CONVERGENCE_INTERVALS
    simpson_phase_count: int = 257
    simpson_anchor_count: int = 21
    simpson_cost_probe_intervals: int = 1_000_000
    simpson_cost_probe_shift_count: int = 9
    simpson_cost_probe_repeat: int = 3
    simpson_target_relative_errors: tuple[float, ...] = (
        1.0e-2,
        1.0e-3,
        1.0e-4,
        1.0e-10,
    )
    affine_upper_age: float = 100.0
    affine_intercept: float = 2.0
    affine_slope: float = 0.01
    adaptive_relative_tolerance: float = 1.0e-10
    adaptive_absolute_tolerance: float = 1.0e-10
    adaptive_tail_probability: float = 1.0e-14
    timing_shift_count: int = 101
    timing_repeat: int = 5
    pyages_timing_batch: int = 5
    adaptive_timing_batch: int = 1
    simpson_timing_batch: int = 100
    pyages_hot_path_evaluation_count: int = 500
    pyages_hot_path_repeat: int = 3
    time_curve_date_min: float = 1980.0
    time_curve_date_max: float = 2025.0
    time_curve_date_count: int = 181
    time_curve_scale: float = 0.1
    time_curve_shift: float = 20.17
    comparison_campaign_proposals: int = 44_343_000
    figure_dpi: int = 600

    @classmethod
    def quick(cls) -> ExperimentConfig:
        """Return a small deterministic configuration for contract tests.

        The reduced protocol still executes the analytic case, CFC-11 case,
        chronology, all timing families, every plot, the report, and the
        manifest.  It is intended to validate wiring and artifact contracts,
        not numerical resolution or machine performance.
        """

        return cls(
            shift_max=20.8,
            shift_count=41,
            scales=(0.1, 0.5),
            regular_intervals=(40, 100),
            simpson_convergence_intervals=(40, 100, 200),
            simpson_phase_count=5,
            simpson_anchor_count=3,
            simpson_cost_probe_intervals=200,
            simpson_cost_probe_shift_count=3,
            simpson_cost_probe_repeat=1,
            timing_shift_count=5,
            timing_repeat=1,
            pyages_timing_batch=1,
            simpson_timing_batch=2,
            pyages_hot_path_evaluation_count=5,
            pyages_hot_path_repeat=1,
            time_curve_date_min=2008.0,
            time_curve_date_max=2012.0,
            time_curve_date_count=9,
            figure_dpi=120,
        )

    def validate(self) -> None:  # noqa: C901
        """Reject values that make the benchmark incomplete or ill-defined.

        Validation covers sampling cardinalities, ordered domains, positive
        scales and tolerances, even Simpson grids, timing repetitions, the
        chronology range, and the adaptive tail probability.  It raises
        :class:`ValueError` at the first violated invariant and otherwise
        returns ``None``.
        """

        if self.shift_count < 3 or self.timing_shift_count < 2:
            raise ValueError("shift counts must provide at least two intervals")
        if not self.shift_min < self.shift_max:
            raise ValueError("shift_min must be smaller than shift_max")
        if not self.scales or any(scale <= 0.0 for scale in self.scales):
            raise ValueError("all exponential scales must be positive")
        if self.figure_focus_scale not in self.scales:
            raise ValueError("figure_focus_scale must be one of the tested scales")
        if not self.regular_intervals or any(
            count <= 0 or count % 2 for count in self.regular_intervals
        ):
            raise ValueError("regular interval counts must be positive and even")
        if not self.simpson_convergence_intervals or any(
            count <= 0 or count % 2 for count in self.simpson_convergence_intervals
        ):
            raise ValueError("Simpson convergence intervals must be positive and even")
        if self.simpson_phase_count < 3 or self.simpson_anchor_count < 2:
            raise ValueError("Simpson convergence needs multiple phases and anchors")
        if (
            self.simpson_cost_probe_intervals <= 0
            or self.simpson_cost_probe_intervals % 2
            or self.simpson_cost_probe_shift_count < 2
            or self.simpson_cost_probe_repeat <= 0
        ):
            raise ValueError("Simpson cost probe settings are invalid")
        if not self.simpson_target_relative_errors or any(
            tolerance <= 0.0 for tolerance in self.simpson_target_relative_errors
        ):
            raise ValueError("Simpson target errors must be positive")
        if self.timing_repeat <= 0 or any(
            value <= 0
            for value in (
                self.pyages_timing_batch,
                self.adaptive_timing_batch,
                self.simpson_timing_batch,
            )
        ):
            raise ValueError("timing repeats and batches must be positive")
        if (
            self.pyages_hot_path_evaluation_count < 2
            or self.pyages_hot_path_repeat <= 0
        ):
            raise ValueError("PyAges hot-path timing settings are invalid")
        if (
            not self.time_curve_date_min < self.time_curve_date_max
            or self.time_curve_date_count < 3
            or self.time_curve_scale <= 0.0
            or self.time_curve_shift < 0.0
        ):
            raise ValueError("CFC time-curve settings are invalid")
        if self.comparison_campaign_proposals <= 0:
            raise ValueError("comparison campaign proposal count must be positive")
        if not 0.0 < self.adaptive_tail_probability < 1.0:
            raise ValueError("adaptive_tail_probability must lie in (0, 1)")
