# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Represent flexible water ages over one explicitly bounded interval."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.special import betainc
from scipy.stats import beta as beta_distribution

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


@register_lpm("beta_bounded")
class BetaBoundedLpm(LpmScipy):
    """Scale a beta distribution to ages from ``tmin`` to ``tmin + delta``."""

    scipy_dist = beta_distribution

    def __init__(
        self,
        alpha: float = 2.0,
        beta: float = 2.0,
        tmin: float = 0.0,
        delta: float = 100.0,
        directory_lpm=None,
    ) -> None:
        """Initialize a bounded beta transit-time distribution.

        ``alpha`` and ``beta`` control the shape, ``tmin`` is the youngest
        possible age, and ``delta`` is the total width in years.
        """
        parameter_values = {
            "alpha": alpha,
            "beta": beta,
            "tmin": tmin,
            "delta": delta,
        }
        parameter_units = {
            "alpha": "dimensionless",
            "beta": "dimensionless",
            "tmin": "year",
            "delta": "year",
        }
        super().__init__(
            "beta_bounded", parameter_values, parameter_units, directory_lpm
        )

    def _scipy_params(self):
        """Map readable shape and support parameters to SciPy's beta law."""
        return (
            (self.p["alpha"], self.p["beta"]),
            self.p["tmin"],
            self.p["delta"],
        )

    def cdf_and_partial_first_moment(
        self, t: npt.ArrayLike
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return cumulative mass and its exact cumulative first moment."""
        alpha = float(self.p["alpha"])
        beta = float(self.p["beta"])
        lower = float(self.p["tmin"])
        width = float(self.p["delta"])
        values = np.asarray(t, dtype=float)
        reduced = np.clip((values - lower) / width, 0.0, 1.0)
        cdf = np.asarray(betainc(alpha, beta, reduced), dtype=float)
        first_moment = lower * cdf + width * alpha / (alpha + beta) * betainc(
            alpha + 1.0, beta, reduced
        )
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, np.asarray(first_moment, dtype=float)
