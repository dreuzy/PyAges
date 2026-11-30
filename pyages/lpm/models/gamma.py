# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines a gamma water-age model from shape and scale parameters.
# Those inputs describe several right-skewed age profiles, from strongly
# young-weighted to peaked, and produce probability functions, age statistics,
# and exact cumulative moments for continuous tracer convolution.

"""Represent a flexible, right-skewed distribution of water ages.

``k`` controls the shape and ``scale`` sets the time scale in years. Their
effects should be read together:

* ``k < 1`` strongly favors the youngest water;
* ``k = 1`` gives the ordinary exponential model;
* ``k > 1`` produces a peak away from age zero;
* increasing ``scale`` stretches the whole distribution toward older ages.

The mean age is ``k * scale`` and the standard deviation is
``sqrt(k) * scale``.
"""

import numpy as np
import numpy.typing as npt
from scipy.special import gammainc
from scipy.stats import gamma

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


@register_lpm("gamma")
class GammaLpm(LpmScipy):
    """Describe non-negative water ages with a two-parameter gamma law."""

    scipy_dist = gamma

    def __init__(self, k=2, scale=10, directory_lpm=None):
        """
        Initialize a gamma transit-time distribution.

        Parameters
        ----------
        k : float
            Dimensionless shape controlling whether density decreases from age
            zero or rises to a later peak.
        scale : float
            Age scale in years. Larger values stretch the distribution.
        directory_lpm : str
            Directory for LPM parameter files.
        """
        parameter_values = {"k": k, "scale": scale}
        parameter_units = {"k": "dimensionless", "scale": "year"}
        super().__init__("gamma", parameter_values, parameter_units, directory_lpm)

    def _scipy_params(self):
        """Use ``k`` as SciPy shape and ``scale`` as its time scale."""
        return (self.p["k"],), 0, self.p["scale"]  # (args), loc, scale

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Return water fraction and age-weighted fraction no older than ``t``."""
        shape = float(self.p["k"])
        scale = float(self.p["scale"])
        if not np.isfinite(shape) or shape <= 0.0:
            raise ValueError(f"Gamma shape must be positive and finite, got {shape}")
        if not np.isfinite(scale) or scale <= 0.0:
            raise ValueError(f"Gamma scale must be positive and finite, got {scale}")

        values = np.asarray(t, dtype=float)
        cdf = np.asarray(self.cdf(values), dtype=float)
        first_moment = np.zeros_like(values, dtype=float)
        positive = values > 0.0
        if np.any(positive):
            first_moment[positive] = (
                shape * scale * gammainc(shape + 1.0, values[positive] / scale)
            )
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment
