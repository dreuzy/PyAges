# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines an exponential water-age model with a minimum transit time.
# A shift excludes younger water and a scale controls the decreasing older tail;
# the model returns probabilities, age statistics, and exact cumulative moments
# consumed by continuous tracer convolution.

"""Represent a system with a minimum water age and an exponential older tail.

The ordinary exponential model includes water arbitrarily close to age zero.
This shifted version moves the entire distribution to the right: ``shift`` is
the youngest possible transit time, then ``mu`` controls how quickly the amount
of older water decreases. Its total mean transit time is therefore
``shift + mu``.

This probability family is the exponential-piston flow model (EPM). It also
represents the special partial exponential model (PEM) whose screened interval
extends to the aquifer base. Use the registered ``pem`` model when both screen
boundaries are finite and their geometry must be represented explicitly.
"""

from pathlib import Path

import numpy.typing as npt
from scipy.stats import expon

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models.exponential import (
    cdf_and_partial_first_moment_from_scale_shift,
)


@register_lpm("exp_shifted")
class ExponentialShiftedLpm(LpmScipy):
    """Combine a piston delay with an exponential age tail (EPM).

    For ``shift=30`` and ``mu=10``, no water is younger than 30 years. Beyond
    that point the density decreases exponentially on a 10-year scale, and the
    mean transit time is 40 years. This distinction is important in calibration:
    increasing ``shift`` delays every parcel, whereas increasing ``mu`` mainly
    lengthens the old-water tail.
    """

    scipy_dist = expon
    convolution_strategy = ConvolutionStrategy.CONTINUOUS

    def __init__(
        self,
        mu: float = 10.0,
        shift: float = 10.0,
        directory_lpm: str | Path | None = None,
    ) -> None:
        """Initialize a shifted-exponential transit-time distribution.

        Parameters
        ----------
        mu : float
            Mean of the exponential component in years. This is the scale of
            the tail, not the mean of the complete shifted distribution.
        shift : float
            Youngest possible transit time in years. The density and cumulative
            probability are zero for younger ages.
        directory_lpm : str or pathlib.Path
            Root containing ``exp_shifted/params.yaml``. The factory normally
            supplies the packaged root; direct construction must provide one.
        """
        parameter_values = {"mu": mu, "shift": shift}
        parameter_units = {"mu": "year", "shift": "year"}
        super().__init__(
            "exp_shifted", parameter_values, parameter_units, directory_lpm
        )

    def _scipy_params(self):
        """Map readable ``shift`` and ``mu`` values to SciPy ``loc`` and scale."""
        return (), self.p["shift"], self.p["mu"]  # (args), loc, scale

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Return exact cumulative and age-weighted mass through each age."""
        return cdf_and_partial_first_moment_from_scale_shift(
            t,
            self.p["mu"],
            self.p["shift"],
        )
