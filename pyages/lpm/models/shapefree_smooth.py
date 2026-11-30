# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Represent a smooth shape-free age density with a Bernstein basis."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.special import betainc
from scipy.stats import beta as beta_distribution

from pyages.config.paths import DIRECTORY_LPM_DATA
from pyages.data_io import lpm_params
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models._stick_breaking import stick_breaking_weights

MODEL_NAME = "shapefree_smooth"


@dataclass(frozen=True)
class SmoothShapeSpec:
    """Store the fixed support and number of Bernstein basis components."""

    support_max: float
    components: int

    @property
    def alpha(self) -> np.ndarray:
        """Return the first beta shape for each ordered Bernstein component."""
        return np.arange(1, self.components + 1, dtype=float)

    @property
    def beta(self) -> np.ndarray:
        """Return the second beta shape for each ordered Bernstein component."""
        return np.arange(self.components, 0, -1, dtype=float)


def _load_spec(
    directory_lpm: str | Path | None,
) -> tuple[Path, lpm_params.LpmParameterSnapshot, SmoothShapeSpec]:
    """Read and validate the fixed Bernstein-basis configuration."""
    resolved_dir = (
        Path(directory_lpm) if directory_lpm is not None else DIRECTORY_LPM_DATA
    )
    snapshot = lpm_params.load_parameter_snapshot(MODEL_NAME, resolved_dir)
    document = snapshot.document_copy()
    config = document.get("shapefree")
    if not isinstance(config, dict):
        raise ValueError(f"{MODEL_NAME}: params.yaml is missing a 'shapefree' section")
    if str(config.get("basis", "")).strip().lower() != "bernstein":
        raise ValueError(f"{MODEL_NAME}: shapefree.basis must be 'bernstein'")
    if str(config.get("parameterization", "")).strip().lower() != "stick_breaking":
        raise ValueError(
            f"{MODEL_NAME}: shapefree.parameterization must be 'stick_breaking'"
        )

    try:
        support_max = float(config["support_max"])
        components = int(config["components"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(
            f"{MODEL_NAME}: support_max and components must be numeric"
        ) from exc
    if not np.isfinite(support_max) or support_max <= 0.0:
        raise ValueError(f"{MODEL_NAME}: support_max must be positive and finite")
    if components < 2 or components != config["components"]:
        raise ValueError(f"{MODEL_NAME}: components must be an integer at least 2")

    parameters = document.get("parameters")
    if not isinstance(parameters, list) or len(parameters) != components - 1:
        raise ValueError(
            f"{MODEL_NAME}: expected {components - 1} latent parameters for "
            f"{components} components"
        )
    return resolved_dir, snapshot, SmoothShapeSpec(support_max, components)


def _parameter_defaults(
    document: dict[str, Any], expected_count: int
) -> tuple[dict[str, float], dict[str, str]]:
    """Read ordered latent starting values and units from the checked YAML."""
    definitions = document.get("parameters")
    if not isinstance(definitions, list) or len(definitions) != expected_count:
        raise ValueError(
            f"{MODEL_NAME}: expected {expected_count} parameter definitions"
        )
    values: dict[str, float] = {}
    units: dict[str, str] = {}
    for index, definition in enumerate(definitions, start=1):
        if not isinstance(definition, dict):
            raise ValueError(f"{MODEL_NAME}: parameter #{index} must be a mapping")
        name = str(definition.get("name", "")).strip()
        if not name:
            raise ValueError(f"{MODEL_NAME}: parameter #{index} is missing a name")
        values[name] = float(definition.get("init", 0.0))
        units[name] = str(definition.get("unit", "-"))
    return values, units


@register_lpm(MODEL_NAME)
class ShapeFreeSmoothLpm(LpmBase):
    """Mix beta-shaped Bernstein components over one fixed finite support."""

    def __init__(self, directory_lpm=None) -> None:
        """Load the fixed basis and initialize its calibratable mixture weights."""
        resolved_dir, snapshot, self._shape = _load_spec(directory_lpm)
        values, units = _parameter_defaults(
            snapshot.document_copy(), self._shape.components - 1
        )
        super().__init__(MODEL_NAME, values, units, str(resolved_dir))
        if self._parameter_document_sha256 != snapshot.parameters_sha256:
            raise RuntimeError(
                f"{MODEL_NAME}: params.yaml changed during model construction"
            )

    def fixed_scientific_state(self) -> dict[str, Any]:
        """Record the finite support and Bernstein basis held fixed in a fit."""
        return {
            "basis": "bernstein",
            "support_max": self._shape.support_max,
            "components": self._shape.components,
        }

    def weights(self) -> np.ndarray:
        """Return non-negative component weights summing exactly to one."""
        return stick_breaking_weights(self.get_parameters_to_array())

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the smooth Bernstein-mixture density in inverse years."""
        values = np.asarray(t, dtype=float)
        reduced = values / self._shape.support_max
        result = np.zeros_like(values, dtype=float)
        inside = (values >= 0.0) & (values <= self._shape.support_max)
        for weight, alpha, beta in zip(
            self.weights(), self._shape.alpha, self._shape.beta, strict=True
        ):
            result[inside] += (
                weight
                * beta_distribution.pdf(reduced[inside], alpha, beta)
                / self._shape.support_max
            )
        return float(result) if values.ndim == 0 else result

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return cumulative mass of the Bernstein mixture."""
        values = np.asarray(t, dtype=float)
        reduced = np.clip(values / self._shape.support_max, 0.0, 1.0)
        result = np.zeros_like(values, dtype=float)
        for weight, alpha, beta in zip(
            self.weights(), self._shape.alpha, self._shape.beta, strict=True
        ):
            result += weight * betainc(alpha, beta, reduced)
        result = np.where(values < 0.0, 0.0, result)
        result = np.where(values >= self._shape.support_max, 1.0, result)
        return float(result) if values.ndim == 0 else result

    def _quantile(self, probability: float) -> float:
        """Invert one mixture probability on the known compact support."""
        if probability <= 0.0:
            return 0.0
        if probability >= 1.0:
            return self._shape.support_max
        quantile = np.asarray(super().cdf_inv(probability), dtype=float)
        return float(quantile)

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Return mixture quantiles by robust inversion on the fixed support."""
        probabilities = self._validated_probabilities(p)
        if probabilities.ndim == 0:
            return self._quantile(float(probabilities))
        result = np.empty_like(probabilities, dtype=float)
        for index in np.ndindex(probabilities.shape):
            result[index] = self._quantile(float(probabilities[index]))
        return result

    def cdf_and_partial_first_moment(
        self, t: npt.ArrayLike
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return cumulative mass and its analytical cumulative first moment."""
        values = np.asarray(t, dtype=float)
        reduced = np.clip(values / self._shape.support_max, 0.0, 1.0)
        first_moment = np.zeros_like(values, dtype=float)
        for weight, alpha, beta in zip(
            self.weights(), self._shape.alpha, self._shape.beta, strict=True
        ):
            first_moment += (
                weight
                * self._shape.support_max
                * alpha
                / (alpha + beta)
                * betainc(alpha + 1.0, beta, reduced)
            )
        first_moment = np.where(values < 0.0, 0.0, first_moment)
        cdf = np.asarray(self.cdf(values), dtype=float)
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment

    def mean(self) -> float:
        """Return the weighted mean of all Bernstein basis components."""
        component_means = (
            self._shape.support_max
            * self._shape.alpha
            / (self._shape.alpha + self._shape.beta)
        )
        return float(np.dot(self.weights(), component_means))

    def std(self) -> float:
        """Return the exact standard deviation of the smooth mixture."""
        alpha = self._shape.alpha
        beta = self._shape.beta
        total = alpha + beta
        component_second_moments = (
            self._shape.support_max**2 * alpha * (alpha + 1.0) / (total * (total + 1.0))
        )
        variance = max(
            0.0,
            float(np.dot(self.weights(), component_second_moments) - self.mean() ** 2),
        )
        return float(np.sqrt(variance))
