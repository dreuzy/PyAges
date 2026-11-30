# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file minimizes a prepared calibration objective with the Nelder--Mead
# search. It can use one start, several starts, or repeated observation draws,
# and returns each converged parameter set as one joint sample-table row.

"""Nelder--Mead calibration and forward uncertainty propagation.

All modes minimize the same chi-square supplied by
:class:`~pyages.calibration.problem.CalibrationProblem`.  ``Simplex`` performs
one optimization, ``Simplex_multi_start`` repeats it from reproducible points
inside the LPM calibration ranges, and ``forward_uncertainty_quantification`` repeats the
calibration for observation draws.  Each converged optimum is stored as one
joint row in :class:`~pyages.lpm.samples.table.LpmSampleTable`.
"""

from __future__ import annotations

from time import perf_counter
from typing import TYPE_CHECKING, Any, Literal, cast

import numpy as np
from scipy.optimize import minimize

from pyages.calibration.methods._binding import CalibrationBinding
from pyages.calibration.objective import normalized_residual_norm
from pyages.calibration.problem import CalibrationProblem
from pyages.lpm.samples.table import LpmSampleTable

if TYPE_CHECKING:
    from pyages.concentrations import Concentrations

SIMPLEX = "Simplex"
MULTI_START = "Simplex_multi_start"
FORWARD_UNCERTAINTY = "forward_uncertainty_quantification"
VALID_METHODS = {SIMPLEX, MULTI_START, FORWARD_UNCERTAINTY}
SimplexMode = Literal[
    "Simplex",
    "Simplex_multi_start",
    "forward_uncertainty_quantification",
]


class Simplex:
    """Calibrate an LPM with Nelder--Mead and optional repeated starts.

    SciPy's bounded Nelder--Mead implementation supplies candidate vectors,
    while the prepared problem remains the sole owner of forward evaluation.
    Failed or internally inconsistent optimizer results raise instead of being
    mixed into the calibrated sample table.
    """

    def __init__(
        self,
        calibration_method: SimplexMode,
        *,
        init_multiples_n: int = 2,
        fuq_n: int = 10,
    ) -> None:
        """Configure one supported Simplex or forward-UQ execution mode."""
        self._binding = CalibrationBinding()
        self.runtime_seconds = 0.0
        if calibration_method not in VALID_METHODS:
            raise ValueError(
                f"Unknown simplex calibration method: {calibration_method}"
            )
        for name, value in (
            ("init_multiples_n", init_multiples_n),
            ("fuq_n", fuq_n),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        self.method = calibration_method
        self.x_tolerance = 1e-8
        self.function_tolerance = 1e-8
        self.initialization_count = init_multiples_n
        self.initialization_seed = 12345
        self.uncertainty_seed = 123456
        self.uncertainty_sample_count = fuq_n
        self._optimization_runs: list[dict[str, Any]] = []
        self._fixed_parameters_used: dict[str, float] = {}

    @property
    def problem(self) -> CalibrationProblem:
        """Return the problem bound by :meth:`run`."""
        return self._binding.problem

    def run(self, problem: CalibrationProblem) -> LpmSampleTable:
        """Bind a prepared problem and execute the configured optimization."""
        self._binding.bind(problem)
        self._fixed_parameters_used = self._binding.lpm.calibration_fixed_parameters()
        return self.perform()

    def perform(self) -> LpmSampleTable:
        """Execute the configured Simplex variant on the bound problem."""
        start = perf_counter()
        self._optimization_runs = []
        if self.method == SIMPLEX:
            results = self._run_single()
        elif self.method == MULTI_START:
            results = self._run_multiple()
        else:
            results = self._run_forward_uncertainty()
        self.runtime_seconds = perf_counter() - start
        return results.add_moments()

    def _run_single(
        self,
        parameters=None,
        *,
        observations: Concentrations | None = None,
    ) -> LpmSampleTable:
        """Run one Nelder--Mead optimization and verify its optimum.

        ``observations`` may be an uncertainty realization.  Its row order is
        used both for the objective arrays and the result concentration names.
        """
        calibration_observations = (
            self._binding.observations if observations is None else observations
        )
        initial = self._binding.lpm.param_init() if parameters is None else parameters
        observed, errors = self._binding.observation_arrays(calibration_observations)
        bounds = list(self._binding.lpm.get_calibration_ranges().values())
        # Nelder--Mead sees only the parameter vector; the objective delegates
        # all scientific calculations to the already prepared problem.
        optimization = minimize(
            self._binding.objective_function,
            initial,
            args=(observed, errors),
            method="nelder-mead",
            bounds=bounds,
            options={
                "xatol": self.x_tolerance,
                "fatol": self.function_tolerance,
                "disp": False,
            },
        )
        if not optimization.success:
            raise RuntimeError(
                "Nelder-Mead calibration did not converge: "
                f"status={optimization.status}, message={optimization.message}"
            )

        # Treat SciPy's termination flag as necessary but not sufficient:
        # independently enforce finite parameters and the model's support.
        optimum = np.asarray(optimization.x, dtype=float)
        if not np.all(
            np.isfinite(optimum)
        ) or not self._binding.lpm.param_within_calibration_range_array(optimum):
            raise RuntimeError(
                f"Nelder-Mead returned invalid parameters: {optimum.tolist()}"
            )
        # Re-evaluate the optimum so persisted concentrations and diagnostics
        # correspond exactly to the parameter row that will be stored.
        chi_square, concentrations = cast(
            tuple[float, list[float]],
            self._binding.objective_function(
                optimum,
                observed,
                errors,
                conc=True,
            ),
        )
        if not np.isfinite(chi_square):
            raise RuntimeError("Nelder-Mead returned a non-finite objective value")
        if not np.isclose(chi_square, optimization.fun, rtol=1e-10, atol=1e-12):
            raise RuntimeError(
                "Nelder-Mead result is inconsistent with a fresh objective evaluation: "
                f"reported={optimization.fun}, recomputed={chi_square}"
            )
        self._optimization_runs.append(
            {
                "status": int(optimization.status),
                "iterations": int(optimization.nit),
                "evaluations": int(optimization.nfev),
                "chi_square": float(chi_square),
            }
        )
        results = LpmSampleTable(
            self._binding.lpm,
            c_names=calibration_observations.observation_keys(),
        )
        results.append_sample(
            {
                name: self._binding.lpm.p[name]
                for name in self._binding.lpm.get_param_names()
            },
            obj_function=normalized_residual_norm(
                chi_square, len(calibration_observations.frame)
            ),
            concentrations=concentrations,
            param_in_bounds=True,
        )
        return results

    def _run_multiple(self) -> LpmSampleTable:
        """Run Nelder-Mead from several reproducible random starts."""
        results = LpmSampleTable(
            self._binding.lpm,
            c_names=self._binding.observations.observation_keys(),
        )
        rng = np.random.default_rng(self.initialization_seed)
        for _ in range(self.initialization_count):
            # Starts are uniform within LPM calibration ranges and share one seeded
            # stream, making their order and values reproducible.
            self._binding.lpm.random_uniform(rng=rng)
            results.append(
                self._run_single(self._binding.lpm.get_parameters_to_array())
            )
        return results

    def _run_forward_uncertainty(self) -> LpmSampleTable:
        """Calibrate several observation draws within measurement errors."""
        results = LpmSampleTable(
            self._binding.lpm,
            c_names=self._binding.observations.observation_keys(),
        )
        # Separate streams keep observation perturbations unchanged when the
        # number or strategy of optimizer initializations is modified.
        uncertainty_rng = np.random.default_rng(self.uncertainty_seed)
        initialization_rng = np.random.default_rng(self.initialization_seed)
        for _ in range(self.uncertainty_sample_count):
            sampled_observations = self._binding.observations.sample_with_errors(
                uncertainty_rng
            )
            for _ in range(self.initialization_count):
                if self.initialization_count == 1:
                    initial = self._binding.lpm.param_init()
                else:
                    self._binding.lpm.random_uniform(rng=initialization_rng)
                    initial = self._binding.lpm.get_parameters_to_array()
                results.append(
                    self._run_single(initial, observations=sampled_observations)
                )
        return results

    def configuration_metadata(self) -> dict[str, Any]:
        """Return the effective Simplex settings for output services."""
        values: dict[str, Any] = {
            "method": self.method,
            "xatol": self.x_tolerance,
            "fatol": self.function_tolerance,
        }
        if self.method in {MULTI_START, FORWARD_UNCERTAINTY}:
            values["initialization_count"] = self.initialization_count
            values["initialization_seed"] = self.initialization_seed
        if self.method == FORWARD_UNCERTAINTY:
            values["fuq_n"] = self.uncertainty_sample_count
            values["uncertainty_seed"] = self.uncertainty_seed
        for name, value in self._fixed_parameters_used.items():
            values[f"fixed_parameter_{name}"] = value
        return values

    def result_metadata(self) -> dict[str, Any]:
        """Return aggregate optimizer termination diagnostics."""
        return {
            "optimization_run_count": len(self._optimization_runs),
            "optimization_iterations_total": sum(
                run["iterations"] for run in self._optimization_runs
            ),
            "optimization_evaluations_total": sum(
                run["evaluations"] for run in self._optimization_runs
            ),
        }


__all__ = [
    "FORWARD_UNCERTAINTY",
    "MULTI_START",
    "SIMPLEX",
    "Simplex",
    "SimplexMode",
]
