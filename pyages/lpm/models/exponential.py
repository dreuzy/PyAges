# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines the one-parameter exponential water-age model.

"""Represent water ages with an exponential distribution controlled by mean age.

The model assigns its greatest density to young water and decreases continuously
toward older ages. PyAges exposes the standard probability functions through the
SciPy-backed LPM interface and registers the model under its configuration name.

This module also evaluates cumulative probability and the partial first moment
analytically. Continuous convolution can therefore integrate the distribution on
a prepared tracer grid without approximating its probability density separately.
"""

import numpy as np
import numpy.typing as npt
from scipy.stats import expon

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


def _exponential_first_moment_remainder(
    reduced_age: npt.NDArray[np.float64],
) -> npt.NDArray[np.float64]:
    r"""Return ``1 - (1 + x) exp(-x)`` without boundary cancellation."""
    with np.errstate(invalid="ignore"):
        direct = -np.expm1(-reduced_age) - reduced_age * np.exp(-reduced_age)
    series = reduced_age**2 * (
        0.5
        + reduced_age
        * (
            -1.0 / 3.0
            + reduced_age
            * (1.0 / 8.0 + reduced_age * (-1.0 / 30.0 + reduced_age / 144.0))
        )
    )
    remainder = np.where(reduced_age < 1.0e-3, series, direct)
    return np.where(np.isposinf(reduced_age), 1.0, remainder)


def cdf_and_partial_first_moment_from_scale_shift(
    t: npt.ArrayLike,
    scale: float,
    shift: float = 0.0,
) -> tuple[npt.ArrayLike, npt.ArrayLike]:
    """Return two exact integrals needed to convolve an exponential age law.

    At every requested age ``t``, the first result is the fraction of water no
    older than ``t``. The second is the age-weighted amount of that same water,
    mathematically ``E[T * 1(T <= t)]``. Convolution uses their differences at
    bin edges to integrate against a piecewise-linear tracer history without
    approximating the probability density on a very fine grid.

    ``shift`` sets the youngest possible age and ``scale`` controls the length
    of the older exponential tail. Before the shift both returned quantities
    are zero.
    """
    scale = float(scale)
    shift = float(shift)
    if not np.isfinite(scale) or scale <= 0.0:
        raise ValueError(f"Exponential scale must be positive and finite, got {scale}")
    if not np.isfinite(shift):
        raise ValueError(f"Exponential shift must be finite, got {shift}")

    values = np.asarray(t, dtype=float)
    cdf = np.zeros_like(values, dtype=float)
    first_moment = np.zeros_like(values, dtype=float)
    supported = values > shift
    if np.any(supported):
        z = (values[supported] - shift) / scale
        component_cdf = -np.expm1(-z)
        component_moment = scale * _exponential_first_moment_remainder(z)
        cdf[supported] = component_cdf
        first_moment[supported] = shift * component_cdf + component_moment

    if values.ndim == 0:
        return float(cdf), float(first_moment)
    return cdf, first_moment


@register_lpm("exp")
class ExponentialLpm(LpmScipy):
    """Represent a continuously mixed system with one mean-age parameter.

    The distribution contains water of every non-negative age. Its density is
    highest at age zero and decreases exponentially, so young water contributes
    most strongly while a long tail retains some old water. ``mu`` is both the
    mean transit time and the exponential scale, in years.
    """

    scipy_dist = expon
    convolution_strategy = ConvolutionStrategy.CONTINUOUS

    def __init__(self, mu=10, directory_lpm=None):
        """Initialize an exponential transit-time distribution.

        Parameters
        ----------
        mu : float
            Mean transit time in years. Larger values make the distribution
            decay more slowly and increase the fraction of old water.
        directory_lpm : str or pathlib.Path
            Root containing ``exp/params.yaml``. The factory normally supplies
            the packaged root; direct construction must provide one explicitly.
        """
        parameter_values = {"mu": mu}
        parameter_units = {"mu": "year"}
        super().__init__("exp", parameter_values, parameter_units, directory_lpm)

    def _scipy_params(self):
        """Map PyAges ``mu`` to SciPy's zero-location exponential scale."""
        return (), 0, self.p["mu"]  # (args), loc, scale

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Return exact cumulative mass and age-weighted mass through ``t``."""
        return cdf_and_partial_first_moment_from_scale_shift(t, self.p["mu"])
