# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Represent a generalized-gamma family containing gamma and Weibull laws."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.special import gammainc, gammaln
from scipy.stats import gengamma

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


@register_lpm("generalized_gamma")
class GeneralizedGammaLpm(LpmScipy):
    """Describe non-negative ages with independent shape and power controls."""

    scipy_dist = gengamma

    def __init__(
        self,
        alpha: float = 2.0,
        power: float = 1.0,
        scale: float = 10.0,
        directory_lpm=None,
    ) -> None:
        """Initialize the positive-power generalized-gamma distribution."""
        parameter_values = {"alpha": alpha, "power": power, "scale": scale}
        parameter_units = {
            "alpha": "dimensionless",
            "power": "dimensionless",
            "scale": "year",
        }
        super().__init__(
            "generalized_gamma", parameter_values, parameter_units, directory_lpm
        )

    def _scipy_params(self):
        """Map ``alpha`` and ``power`` to SciPy's ``a`` and ``c`` shapes."""
        return (self.p["alpha"], self.p["power"]), 0.0, self.p["scale"]

    def _mean_value(self) -> float:
        """Evaluate the mean through log-gamma differences for stability."""
        alpha = float(self.p["alpha"])
        power = float(self.p["power"])
        scale = float(self.p["scale"])
        return float(scale * np.exp(gammaln(alpha + 1.0 / power) - gammaln(alpha)))

    def mean(self) -> float:
        """Return the exact mean age in years."""
        mean = self._mean_value()
        if not np.isfinite(mean) or mean < 0.0:
            raise ValueError(
                f"Generalized-gamma parameters must produce a finite mean, got {mean}"
            )
        return mean

    def cdf_and_partial_first_moment(
        self, t: npt.ArrayLike
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return cumulative mass and its exact cumulative first moment."""
        alpha = float(self.p["alpha"])
        power = float(self.p["power"])
        scale = float(self.p["scale"])
        values = np.asarray(t, dtype=float)
        reduced = np.zeros_like(values, dtype=float)
        positive = values > 0.0
        with np.errstate(over="ignore", invalid="ignore"):
            reduced[positive] = np.power(values[positive] / scale, power)
        cdf = np.zeros_like(values, dtype=float)
        cdf[positive] = gammainc(alpha, reduced[positive])
        cdf[np.isnan(values)] = np.nan
        first_moment = np.zeros_like(values, dtype=float)
        first_moment[positive] = self._mean_value() * gammainc(
            alpha + 1.0 / power, reduced[positive]
        )
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment
