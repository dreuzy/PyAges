# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Benchmark-local bridge from TracerLPM to native PyAges coordinates.

This module deliberately does not add a public parameterization protocol to
PyAges.  It presents the three coordinate systems required by this benchmark
to :func:`pyages.calibration.invert_lpm` and converts them to the existing LPM
parameters immediately before each forward evaluation.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt
import pandas as pd

from pyages.calibration import CalibrationProblem
from pyages.concentrations import Concentrations
from pyages.lpm.core.lpm_base import LpmBase

if TYPE_CHECKING:
    from pathlib import Path


MODEL_NAMES = {"EMM": "exp", "EPM": "exp_shifted", "DM": "ig"}
PARAMETER_NAMES = {"EMM": ["tau"], "EPM": ["tau", "eta"], "DM": ["tau", "DP"]}
NATIVE_PARAMETER_NAMES = {
    "EMM": ["mu"],
    "EPM": ["mu", "shift"],
    "DM": ["mu", "sigma"],
}
COORDINATE_DEFINITIONS = {
    "EMM": {"mu": "tau"},
    "EPM": {
        "mu": "tau / eta",
        "shift": "tau * (1 - 1 / eta)",
    },
    "DM": {"mu": "tau", "sigma": "tau * sqrt(2 * DP)"},
}


def parameter_space(
    case: Mapping[str, Any],
) -> tuple[list[str], dict[str, tuple[float, float]], list[dict[str, float]]]:
    """Return declared bounds and starts in TracerLPM coordinates."""
    model_name = str(case["model"])
    if model_name not in PARAMETER_NAMES:
        raise ValueError("Le pilote PyAges accepte EMM, EPM ou DM")
    names = PARAMETER_NAMES[model_name]
    bounds: dict[str, tuple[float, float]] = {}
    for name in names:
        raw_bounds = case["bounds"][name]
        if len(raw_bounds) != 2:
            raise ValueError(f"La borne de {name} doit contenir deux valeurs")
        lower, upper = (float(value) for value in raw_bounds)
        if not np.isfinite([lower, upper]).all() or lower >= upper:
            raise ValueError(f"La borne de {name} doit être finie et croissante")
        bounds[name] = (lower, upper)

    raw_starts: Sequence[Any]
    if model_name == "EMM":
        raw_starts = [[value] for value in case["initial_values"]["tau"]]
    else:
        raw_starts = case["initial_values"]
    starts = []
    for raw in raw_starts:
        values = np.asarray(raw, dtype=float)
        if values.shape != (len(names),) or not np.all(np.isfinite(values)):
            raise ValueError("Chaque point initial doit définir tous les paramètres")
        start = dict(zip(names, values.tolist(), strict=True))
        if any(not bounds[name][0] <= start[name] <= bounds[name][1] for name in names):
            raise ValueError("Chaque point initial doit respecter les bornes")
        starts.append(start)
    if not starts:
        raise ValueError("Au moins un point initial est requis")
    return list(names), bounds, starts


class BenchmarkCoordinateLpm(LpmBase):
    """Expose one native LPM in the benchmark's TracerLPM coordinates."""

    def __init__(
        self,
        native_lpm: LpmBase,
        model_name: str,
        bounds: Mapping[str, tuple[float, float]],
        initial_parameters: Mapping[str, float],
    ) -> None:
        if model_name not in PARAMETER_NAMES:
            raise ValueError(f"Modèle de benchmark inconnu: {model_name!r}")
        self._native_lpm = native_lpm
        self._model_name = model_name
        self._names = list(PARAMETER_NAMES[model_name])
        self._bounds: dict[str, tuple[float, float]] = {
            name: (float(bounds[name][0]), float(bounds[name][1]))
            for name in self._names
        }
        self._initial = {name: float(initial_parameters[name]) for name in self._names}
        self._values = dict(self._initial)
        self.set_param_from_array([self._values[name] for name in self._names])

    def __deepcopy__(self, memo: dict[int, object]) -> BenchmarkCoordinateLpm:
        """Copy native mutable state while retaining the declared coordinates."""
        copied = type(self)(
            deepcopy(self._native_lpm, memo),
            self._model_name,
            self._bounds,
            self._initial,
        )
        copied.set_param_from_array(self.get_parameters_to_array())
        memo[id(self)] = copied
        return copied

    def __getattr__(self, name: str) -> Any:
        """Delegate the physical distribution interface to the native LPM."""
        return getattr(self._native_lpm, name)

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Delegate density evaluation to the native distribution."""
        return self._native_lpm.pdf(t)

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Delegate cumulative probability to the native distribution."""
        return self._native_lpm.cdf(t)

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Delegate quantiles, including native numerical safeguards."""
        return self._native_lpm.cdf_inv(p)

    def cdf_and_partial_first_moment(
        self, t: npt.ArrayLike
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Delegate the continuous-convolution moment pair."""
        return self._native_lpm.cdf_and_partial_first_moment(t)

    def mean(self) -> float:
        """Return the native distribution mean."""
        return self._native_lpm.mean()

    def std(self) -> float:
        """Return the native distribution standard deviation."""
        return self._native_lpm.std()

    @property
    def parameter_units(self) -> dict[str, str]:
        """Return the units of the benchmark coordinates."""
        return {
            name: "year" if name == "tau" else "dimensionless" for name in self._names
        }

    def get_param_names(self) -> list[str]:
        """Return the exact TracerLPM-compatible parameter order."""
        return list(self._names)

    def get_parameters_to_array(self) -> list[float]:
        """Return current values in benchmark coordinate order."""
        return [self._values[name] for name in self._names]

    def get_calibration_ranges(self) -> dict[str, tuple[float, float]]:
        """Return the case-specific benchmark bounds."""
        return dict(self._bounds)

    def get_calibration_range(self, key: str) -> tuple[float, float]:
        """Return one case-specific benchmark interval."""
        return self._bounds[key]

    def get_calibration_range_width(self, param_name: str) -> float:
        """Return one case-specific benchmark interval width."""
        lower, upper = self.get_calibration_range(param_name)
        return upper - lower

    def param_init(self) -> list[float]:
        """Return the first declared benchmark start for target provenance."""
        return [self._initial[name] for name in self._names]

    def param_within_calibration_range_array(self, params: npt.ArrayLike) -> bool:
        """Check one ordered benchmark-coordinate vector against case bounds."""
        try:
            vector = np.asarray(params, dtype=float)
        except (TypeError, ValueError):
            return False
        if vector.shape != (len(self._names),) or not np.all(np.isfinite(vector)):
            return False
        return all(
            self._bounds[name][0] <= value <= self._bounds[name][1]
            for name, value in zip(self._names, vector, strict=True)
        )

    def set_param_from_array(self, param: npt.ArrayLike) -> None:
        """Convert one benchmark vector and configure the native LPM."""
        vector = np.asarray(param, dtype=float)
        if vector.shape != (len(self._names),) or not np.all(np.isfinite(vector)):
            raise ValueError(f"Expected {len(self._names)} finite benchmark parameters")
        native = _to_native_parameters(self._model_name, vector)
        self._native_lpm.set_param_from_array(native)
        self._values = dict(zip(self._names, vector.tolist(), strict=True))

    def fixed_scientific_state(self) -> Mapping[str, Any]:
        """Identify the local coordinate conversion in target provenance."""
        return {
            "native_fixed_state": dict(self._native_lpm.fixed_scientific_state()),
            "benchmark_coordinate_adapter_version": 1,
            "benchmark_model": self._model_name,
            "coordinate_conversion": COORDINATE_DEFINITIONS[self._model_name],
        }

    def coordinate_provenance(self) -> dict[str, Any]:
        """Return a JSON-compatible description of this conversion layer."""
        return {
            "adapter": (
                "validation.tracerlpm.benchmark.scripts."
                "pyages_inversion_adapter.BenchmarkCoordinateLpm"
            ),
            "adapter_version": 1,
            "model": self._model_name,
            "names": list(self._names),
            "native_model": self._native_lpm.name,
            "native_parameters": list(NATIVE_PARAMETER_NAMES[self._model_name]),
            "conversion": dict(COORDINATE_DEFINITIONS[self._model_name]),
        }


def _to_native_parameters(model_name: str, values: np.ndarray) -> list[float]:
    """Map EMM, EPM, or DM coordinates to the existing PyAges LPM."""
    tau = float(values[0])
    if model_name == "EMM":
        return [tau]
    secondary = float(values[1])
    if model_name == "EPM":
        eta = secondary
        if eta <= 0.0:
            raise ValueError("eta doit être strictement positif")
        return [tau / eta, tau * (1.0 - 1.0 / eta)]
    if secondary <= 0.0:
        raise ValueError("DP doit être strictement positif")
    return [tau, tau * np.sqrt(2.0 * secondary)]


def prepare_problem(
    config: Mapping[str, Any],
    case: Mapping[str, Any],
    observation_rows: Sequence[Mapping[str, Any]],
    errors: np.ndarray,
    *,
    tracer_data_directory: Path,
) -> tuple[
    CalibrationProblem,
    BenchmarkCoordinateLpm,
    list[dict[str, float]],
    dict[str, tuple[float, float]],
]:
    """Prepare a public ``CalibrationProblem`` and attach the local adapter."""
    names, bounds, starts = parameter_space(case)
    if errors.shape != (len(observation_rows),):
        raise ValueError("Une incertitude est requise pour chaque observation")
    frame = pd.DataFrame(
        {
            "element": [str(row["tracer"]) for row in observation_rows],
            "concentration": [
                float(row["observed_concentration"]) for row in observation_rows
            ],
            "error": np.asarray(errors, dtype=float),
            "unit": [str(row["unit"]) for row in observation_rows],
            "date": [float(config["observation_year"])] * len(observation_rows),
        }
    )
    problem = CalibrationProblem(
        Concentrations.from_dataframe(frame),
        MODEL_NAMES[str(case["model"])],
        tracer_data_directory=tracer_data_directory,
        explore_objective=False,
        explore_reachable=False,
    ).prepare()
    assert problem.lpm is not None
    adapter = BenchmarkCoordinateLpm(
        problem.lpm,
        str(case["model"]),
        bounds,
        starts[0],
    )
    problem.lpm = adapter
    assert adapter.get_param_names() == names
    return problem, adapter, starts, bounds


__all__ = [
    "BenchmarkCoordinateLpm",
    "COORDINATE_DEFINITIONS",
    "MODEL_NAMES",
    "PARAMETER_NAMES",
    "parameter_space",
    "prepare_problem",
]
