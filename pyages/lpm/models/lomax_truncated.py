# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Represent a heavy Lomax tail with an explicit finite maximum age."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.registry import register_lpm


def _power_integral(exponent: float, log_upper: float) -> float:
    """Return ``integral_1^upper y**exponent dy`` without cancellation."""
    denominator = exponent + 1.0
    if abs(denominator) < 1.0e-12:
        return log_upper
    return float(np.expm1(denominator * log_upper) / denominator)


@register_lpm("lomax_truncated")
class LomaxTruncatedLpm(LpmBase):
    """Use a normalized Lomax density only up to ``max_age``."""

    def __init__(
        self,
        shape: float = 1.5,
        scale: float = 20.0,
        max_age: float = 500.0,
        directory_lpm=None,
    ) -> None:
        """Initialize a finite-support, heavy-tailed transit-time law."""
        parameter_values = {
            "shape": shape,
            "scale": scale,
            "max_age": max_age,
        }
        parameter_units = {
            "shape": "dimensionless",
            "scale": "year",
            "max_age": "year",
        }
        super().__init__(
            "lomax_truncated", parameter_values, parameter_units, directory_lpm
        )

    def _normalization(self) -> float:
        """Return base Lomax mass lying below the configured maximum age."""
        shape = float(self.p["shape"])
        scale = float(self.p["scale"])
        maximum = float(self.p["max_age"])
        return float(-np.expm1(-shape * np.log1p(maximum / scale)))

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the normalized heavy-tail density inside its finite support."""
        values = np.asarray(t, dtype=float)
        shape = float(self.p["shape"])
        scale = float(self.p["scale"])
        maximum = float(self.p["max_age"])
        result = np.zeros_like(values, dtype=float)
        inside = (values >= 0.0) & (values <= maximum)
        result[inside] = (
            shape
            / scale
            * np.power(1.0 + values[inside] / scale, -shape - 1.0)
            / self._normalization()
        )
        return float(result) if values.ndim == 0 else result

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the cumulative probability below each requested age."""
        values = np.asarray(t, dtype=float)
        shape = float(self.p["shape"])
        scale = float(self.p["scale"])
        maximum = float(self.p["max_age"])
        clipped = np.clip(values, 0.0, maximum)
        result = -np.expm1(-shape * np.log1p(clipped / scale)) / self._normalization()
        result = np.where(values < 0.0, 0.0, result)
        result = np.where(values >= maximum, 1.0, result)
        return float(result) if values.ndim == 0 else np.asarray(result, dtype=float)

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Return the analytical quantile of the normalized truncation."""
        probabilities = self._validated_probabilities(p)
        shape = float(self.p["shape"])
        scale = float(self.p["scale"])
        maximum = float(self.p["max_age"])
        base_probability = probabilities * self._normalization()
        result = scale * np.expm1(-np.log1p(-base_probability) / shape)
        result = np.where(probabilities >= 1.0, maximum, result)
        return float(result) if probabilities.ndim == 0 else result

    def _raw_partial_moments(
        self, upper: npt.ArrayLike
    ) -> tuple[np.ndarray, np.ndarray]:
        """Return normalized first and second raw moments up to ``upper``."""
        values = np.asarray(upper, dtype=float)
        shape = float(self.p["shape"])
        scale = float(self.p["scale"])
        maximum = float(self.p["max_age"])
        clipped = np.clip(values, 0.0, maximum)
        log_upper = np.log1p(clipped / scale)

        first = np.empty_like(values, dtype=float)
        second = np.empty_like(values, dtype=float)
        for index in np.ndindex(values.shape):
            logarithm = float(log_upper[index])
            first[index] = (
                scale
                * shape
                * (
                    _power_integral(-shape, logarithm)
                    - _power_integral(-shape - 1.0, logarithm)
                )
            )
            second[index] = (
                scale**2
                * shape
                * (
                    _power_integral(1.0 - shape, logarithm)
                    - 2.0 * _power_integral(-shape, logarithm)
                    + _power_integral(-shape - 1.0, logarithm)
                )
            )
        normalization = self._normalization()
        return first / normalization, second / normalization

    def cdf_and_partial_first_moment(
        self, t: npt.ArrayLike
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return cumulative mass and its exact cumulative first moment."""
        values = np.asarray(t, dtype=float)
        cdf = np.asarray(self.cdf(values), dtype=float)
        first, _ = self._raw_partial_moments(values)
        if values.ndim == 0:
            return float(cdf), float(first)
        return cdf, first

    def mean(self) -> float:
        """Return the exact mean of the truncated distribution."""
        first, _ = self._raw_partial_moments(np.asarray(self.p["max_age"]))
        return float(first)

    def std(self) -> float:
        """Return the exact standard deviation of the truncated distribution."""
        first, second = self._raw_partial_moments(np.asarray(self.p["max_age"]))
        variance = max(0.0, float(second - first**2))
        return float(np.sqrt(variance))
