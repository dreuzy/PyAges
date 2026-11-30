# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines a model in which all sampled water has one exact transit age.
# Its age parameter produces a step CDF and direct tracer evaluation at that age;
# only generic PDF sampling and plots replace the mathematical point mass with a
# narrow finite curve.

"""Represent the idealized case in which all sampled water has one exact age.

With ``mu=10``, 100% of the modeled water has a transit time of exactly
10 years. Convolution therefore reads the tracer history at that one age rather
than integrating over a range.

A mathematical Dirac mass is an infinitely narrow spike and has no ordinary
finite PDF curve. The ``pdf`` method builds a narrow display approximation only
for plotting; scientific convolution continues to use the exact age ``mu``.
"""

import numpy as np

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models._dirac_approximation import (
    build_regularized_dirac_pdf,
)


@register_lpm("dirac")
class DiracLpm(LpmBase):
    """Assign the entire water fraction to the single age ``mu``."""

    convolution_strategy = ConvolutionStrategy.DIRAC

    def __init__(self, mu=10, directory_lpm=None):
        """
        Initialize a Dirac LPM.

        Parameters
        ----------
        mu : float, optional
            Exact transit time shared by all modeled water, in years.
        directory_lpm : str or None
            Directory containing LPM parameter files.
        """
        parameter_values = {"mu": mu}
        parameter_units = {"mu": "year"}
        super().__init__("dirac", parameter_values, parameter_units, directory_lpm)

    def get_dirac_time(self):
        """Return the single age at which convolution reads the tracer history."""
        return self.p["mu"]

    def set_interp(self):
        """Build a narrow visible peak standing in for the exact-age mass."""
        # Visualization width of the exact point mass.
        width = max(1, self.get_calibration_range_width("mu") / 200)
        # Sampling grid extends beyond the configured calibration range.
        td = 1.2 * self.get_calibration_range("mu")[1] * np.arange(0, 201) / 200
        self.f = build_regularized_dirac_pdf(
            td,
            centers=[self.p["mu"]],
            weights=[1.0],
            width=width,
        )

    def pdf(self, t):
        """Return the regularized point-mass density used for visualization."""
        self.set_interp()
        return self.f(t)

    def cdf(self, t):
        """Return zero before ``mu`` and one from ``mu`` onward."""
        values = np.asarray(t, dtype=float)
        result = (values >= self.p["mu"]).astype(float)
        return float(result) if values.ndim == 0 else result

    def cdf_inv(self, p):
        """Return the spike location for probabilities in ``[0, 1]``."""
        probabilities = self._validated_probabilities(p)
        result = np.full_like(probabilities, float(self.p["mu"]), dtype=float)
        return float(result) if probabilities.ndim == 0 else result

    def mean(self):
        """Return ``mu`` because every water parcel has that age."""
        return self.p["mu"]

    def std(self):
        """Return zero because there is no spread around the single age."""
        return 0.0
