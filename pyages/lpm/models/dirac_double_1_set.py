# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines a two-age model with one fixed age and one calibrated age.
# The free age and mixing rate form the sampled parameter vector, while the fixed
# age is retained as scientific state; convolution evaluates both point masses
# directly and the finite PDF exists only for plotting.

"""Split water between one calibrated age and one age fixed by the study.

``mufree`` is allowed to vary during calibration, whereas ``muset`` is supplied
once when the model is created and remains fixed. ``rate`` is the fraction at
``mufree``; the remaining fraction is at ``muset``.

For ``mufree=10``, ``muset=70``, and ``rate=0.2``, calibration sees two sampled
parameters (``mufree`` and ``rate``), while the scientific model still records
the fixed 70-year component in its provenance.
"""

import numpy as np

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models._dirac_approximation import (
    build_regularized_dirac_pdf,
)


@register_lpm("dirac_double_1_set")
class DiracDouble1SetLpm(LpmBase):
    """Combine one calibrated exact age with one fixed exact age.

    This registered variant uses the same ``DIRAC_DOUBLE`` convolution
    strategy as :class:`DiracDoubleLpm`; it is not a separate scientific LPM
    family.
    """

    convolution_strategy = ConvolutionStrategy.DIRAC_DOUBLE

    def __init__(self, mufree=10, muset=70, rate=0.2, directory_lpm=None):
        """
        Initialize a double-Dirac LPM with one fixed spike.

        Parameters
        ----------
        mufree : float
            Location of the free spike (years).
        muset : float
            Location of the fixed spike (years).
        rate : float
            Fraction of water assigned to the calibrated age.
        directory_lpm : str or None
            Directory containing LPM parameter files.
        """
        self.__muset = muset
        parameter_values = {"mufree": mufree, "rate": rate}
        parameter_units = {"mufree": "year", "rate": "-"}
        super().__init__(
            "dirac_double_1_set",
            parameter_values,
            parameter_units,
            directory_lpm,
        )

    def get_dirac_double_time(self):
        """Return the calibrated and fixed ages used for tracer lookup."""
        return [self.p["mufree"], self.__muset]

    def fixed_scientific_state(self) -> dict[str, float]:
        """Record ``muset`` even though calibration does not sample it."""
        return {"muset": self.__muset}

    def set_interp(self):
        """Build the finite-width PDF approximation used for visualization."""
        # Common visualization width of the exact point masses.
        width = max(
            1, self.get_calibration_range_width("mufree") / 200, self.__muset / 200
        )
        # This grid is unrelated to the direct Dirac convolution algorithm.
        td = (
            1.2
            * (self.get_calibration_range("mufree")[1] + self.__muset)
            * np.arange(0, 201)
            / 200
        )
        self.f = build_regularized_dirac_pdf(
            td,
            centers=[self.p["mufree"], self.__muset],
            weights=[self.p["rate"], 1.0 - self.p["rate"]],
            width=width,
        )

    def pdf(self, t):
        """Return the regularized two-spike density used for visualization."""
        self.set_interp()
        return self.f(t)

    def cdf(self, t):
        """Return the cumulative distribution function at time ``t``."""
        values = np.asarray(t, dtype=float)
        result = self.p["rate"] * (values >= self.p["mufree"]).astype(int) + (
            1 - self.p["rate"]
        ) * (values >= self.__muset).astype(int)
        return float(result) if values.ndim == 0 else result

    def cdf_inv(self, p):
        """Return the generalized quantile of the two-spike distribution."""
        probabilities = self._validated_probabilities(p)
        result = np.where(
            probabilities <= self.p["rate"],
            self.p["mufree"],
            self.__muset,
        )
        return float(result) if probabilities.ndim == 0 else result

    def mean(self):
        """Return the two ages averaged using their water fractions."""
        return self.p["rate"] * self.p["mufree"] + (1 - self.p["rate"]) * self.__muset

    def std(self):
        """Return the age spread created by the two separated water fractions."""
        return np.sqrt(
            self.p["rate"]
            * (1 - self.p["rate"])
            * (self.__muset - self.p["mufree"]) ** 2
        )
