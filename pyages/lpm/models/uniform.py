# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines a uniform water-age model from an interval start and width.
# Every transit time inside that interval receives equal probability, and the
# model returns SciPy probability functions, age statistics, and exact cumulative
# moments for continuous tracer convolution.

"""Represent equal probability across one finite interval of water ages.

``tmin`` is the youngest possible age and ``delta`` is the interval width. For
``tmin=2`` and ``delta=10``, all ages from 2 to 12 years are equally likely and
all ages outside that interval have zero probability. The mean age is then
7 years.

This is also the probability law of the classical linear-piston flow model:
``tmin`` is its piston delay and ``delta`` is the span of its linear-flow
component. Setting ``tmin=0`` gives the unshifted linear model. The historical
model names therefore do not require duplicate registered implementations.
"""

import numpy as np
import numpy.typing as npt
from scipy.stats import uniform

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


@register_lpm("uniform")
class UniformLpm(LpmScipy):
    """Assign equal density to ages in one linear/linear-piston interval."""

    scipy_dist = uniform

    def __init__(self, tmin=2, delta=10, directory_lpm=None):
        """
        Initialize a uniform transit-time distribution.

        Parameters
        ----------
        tmin : float
            Youngest possible water age in years.
        delta : float
            Strictly positive width of the age interval in years.
        directory_lpm : str
            Directory for LPM parameter files.
        """
        parameter_values = {"tmin": tmin, "delta": delta}
        parameter_units = {"tmin": "year", "delta": "year"}
        super().__init__("uniform", parameter_values, parameter_units, directory_lpm)

    def _scipy_params(self):
        """Map the youngest age and interval width to SciPy ``loc`` and scale."""
        # SciPy's uniform law covers [loc, loc + scale].
        return (), self.p["tmin"], self.p["delta"]  # (args), loc, scale

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Return water fraction and age-weighted fraction no older than ``t``."""
        lower = float(self.p["tmin"])
        width = float(self.p["delta"])
        if not np.isfinite(lower):
            raise ValueError(f"Uniform lower bound must be finite, got {lower}")
        if not np.isfinite(width) or width <= 0.0:
            raise ValueError(f"Uniform width must be positive and finite, got {width}")

        values = np.asarray(t, dtype=float)
        cdf = np.clip((values - lower) / width, 0.0, 1.0)
        clipped = np.clip(values, lower, lower + width)
        first_moment = np.where(
            values > lower,
            (clipped - lower) * (clipped + lower) / (2.0 * width),
            0.0,
        )
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment
