# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines a Weibull water-age model from shape and scale parameters.
# These inputs can describe decreasing or peaked transit-time probabilities and
# produce standard probability functions, age statistics, and exact cumulative
# moments for continuous tracer convolution.

"""Represent water ages with a Weibull shape and time scale.

The dimensionless ``k`` parameter changes the qualitative form:

* ``k < 1`` gives a density that decreases from very young water;
* ``k = 1`` recovers an exponential distribution;
* ``k > 1`` gives a peak at a positive age.

``lambda`` stretches or compresses the age axis in years. It is a characteristic
scale, not generally the mean age.
"""

import numpy as np
import numpy.typing as npt
from scipy.special import gamma as gamma_function
from scipy.special import gammainc
from scipy.stats import weibull_min

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


@register_lpm("weibull")
class WeibullLpm(LpmScipy):
    """Describe decreasing or peaked non-negative water-age distributions."""

    scipy_dist = weibull_min

    def __init__(self, k=1.0, lambda_=1.0, directory_lpm=None):
        """
        Initialize a Weibull transit-time distribution.

        Parameters
        ----------
        k : float
            Dimensionless shape controlling the form near age zero and the peak.
        lambda_ : float
            Characteristic age scale in years. The Python spelling ``lambda_``
            avoids the reserved word ``lambda``; YAML uses ``lambda``.
        directory_lpm : str, optional
            Directory for LPM parameter files.
        """
        parameter_values = {"k": k, "lambda": lambda_}
        parameter_units = {"k": "dimensionless", "lambda": "year"}
        super().__init__("weibull", parameter_values, parameter_units, directory_lpm)

    def _scipy_params(self):
        """Use ``k`` as SciPy shape and ``lambda`` as its age scale."""
        return (self.p["k"],), 0, self.p["lambda"]  # (args), loc, scale

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Return water fraction and age-weighted fraction no older than ``t``."""
        shape = float(self.p["k"])
        scale = float(self.p["lambda"])
        if not np.isfinite(shape) or shape <= 0.0:
            raise ValueError(f"Weibull shape must be positive and finite, got {shape}")
        if not np.isfinite(scale) or scale <= 0.0:
            raise ValueError(f"Weibull scale must be positive and finite, got {scale}")

        values = np.asarray(t, dtype=float)
        cdf = np.zeros_like(values, dtype=float)
        first_moment = np.zeros_like(values, dtype=float)
        positive = values > 0.0
        if np.any(positive):
            with np.errstate(over="ignore", invalid="ignore"):
                reduced_age = np.power(values[positive] / scale, shape)
            cdf[positive] = -np.expm1(-reduced_age)
            moment_shape = 1.0 + 1.0 / shape
            first_moment[positive] = (
                scale
                * gamma_function(moment_shape)
                * gammainc(moment_shape, reduced_age)
            )
        cdf[np.isnan(values)] = np.nan
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment
