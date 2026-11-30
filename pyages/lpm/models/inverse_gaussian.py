# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines an inverse-Gaussian water-age model from a mean and standard
# deviation expressed in years. It converts those physical inputs to SciPy's
# parameters and returns probabilities, robust quantiles, age statistics, and
# exact cumulative moments for continuous tracer convolution.

"""Represent a peaked water-age distribution with a long old-water tail.

PyAges uses two directly interpretable parameters:

* ``mu`` is the mean transit time in years;
* ``sigma`` is the standard deviation of transit times in years.

For a fixed mean, increasing ``sigma`` broadens the distribution and strengthens
its asymmetric old-water tail. SciPy uses a less intuitive parameterization, so
this module performs the conversion internally while keeping the public PyAges
parameters physical.

Reference
---------
Waugh, D., and T. Hall (2002), Age of stratospheric air: Theory, observations,
and models, Reviews of Geophysics, 40(4), 1-1-1-26,
doi:https://doi.org/10.1029/2000RG000101.

"""

import numpy as np
import numpy.typing as npt
from scipy.special import log_ndtr, ndtr
from scipy.stats import invgauss

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models._inverse_gaussian_numerics import inverse_gaussian_quantiles


def scipy_params_from_mean_std(mean_age: float, std_age: float) -> tuple[float, float]:
    r"""Translate physical mean and spread into SciPy's internal coordinates.

    This translation is bookkeeping, not a change of scientific meaning. A
    PyAges model with ``mu=20`` and ``sigma=5`` still has a mean of 20 years and
    a standard deviation of 5 years after SciPy receives the converted values.

    With physical mean :math:`M>0`, standard deviation :math:`S>0`, and
    inverse-Gaussian shape :math:`\lambda=M^3/S^2`, SciPy's convention is
    ``invgauss(mu=S**2/M**2, scale=lambda)``. This mapping gives mean ``M``
    and standard deviation ``S``; SciPy's ``mu`` is dimensionless and must not
    be confused with PyAges's physical ``mu`` parameter.
    """
    if mean_age <= 0:
        raise ValueError(f"Inverse Gaussian mean_age must be positive, got {mean_age}")
    if std_age <= 0:
        raise ValueError(f"Inverse Gaussian std_age must be positive, got {std_age}")
    shape = (std_age / mean_age) ** 2
    scale = mean_age**3 / std_age**2
    return shape, scale


def cdf_and_partial_first_moment_from_mean_std(
    t: npt.ArrayLike,
    mean_age: float,
    std_age: float,
) -> tuple[npt.ArrayLike, npt.ArrayLike]:
    r"""Return water fraction and age-weighted fraction no older than ``t``.

    The first result answers how much modeled water has age at most ``t``. The
    second weights that same fraction by age and is used for exact continuous
    tracer convolution.

    PyAges uses the inverse-Gaussian density

    .. math::

       g(x)=\sqrt{\frac{\lambda}{2\pi x^3}}
       \exp\left[-\frac{\lambda(x-M)^2}{2M^2x}\right],\quad x>0,

    with :math:`M=\mathtt{mean_age}` and
    :math:`\lambda=M^3/\mathtt{std_age}^2`, all dimensional quantities being
    in years. The second result is :math:`E[X\,1(X\leq t)]` in years, not a
    conditional mean.

    Non-positive ages return zero; positive infinity returns ``(1, M)``.
    ``log_ndtr`` is used for the reflected CDF term to avoid overflow for
    narrow distributions.
    """
    scipy_params_from_mean_std(mean_age, std_age)
    values = np.asarray(t, dtype=float)
    cdf = np.zeros_like(values, dtype=float)
    first_moment = np.zeros_like(values, dtype=float)
    positive_finite = (values > 0.0) & np.isfinite(values)
    if np.any(positive_finite):
        ages = values[positive_finite]
        shape_parameter = mean_age**3 / std_age**2
        root = np.sqrt(shape_parameter / ages)
        direct = ndtr(root * (ages / mean_age - 1.0))
        reflected_log = 2.0 * shape_parameter / mean_age + log_ndtr(
            -root * (ages / mean_age + 1.0)
        )
        reflected = np.exp(np.minimum(reflected_log, 0.0))
        cdf[positive_finite] = np.clip(direct + reflected, 0.0, 1.0)
        first_moment[positive_finite] = np.clip(
            mean_age * (direct - reflected),
            0.0,
            mean_age,
        )
    positive_infinite = np.isposinf(values)
    if np.any(positive_infinite):
        cdf[positive_infinite] = 1.0
        first_moment[positive_infinite] = mean_age
    if values.ndim == 0:
        return float(cdf), float(first_moment)
    return cdf, first_moment


@register_lpm("ig")
class InverseGaussianLpm(LpmScipy):
    r"""Use a physical mean and spread to describe inverse-Gaussian water ages.

    ``mu`` is mean transit time and ``sigma`` is its standard deviation, both
    in years. They are converted internally to SciPy's dimensionless shape
    and dimensional scale; see :func:`scipy_params_from_mean_std`. The support
    is strictly positive age and the distribution integrates to one on
    ``(0, infinity)``.

    The scientific convention and migration from the former SciPy-coordinate
    interpretation are documented in ``docs/scientific-methods.md`` and
    ``docs/scientific-migration-ig-decay.md``.
    """

    scipy_dist = invgauss

    def __init__(self, mu=10, sigma=2, directory_lpm=None):
        """
        Initialize an inverse-Gaussian transit-time distribution.

        Parameters
        ----------
        mu : float
            Mean transit time in years.
        sigma : float
            Standard deviation of transit time in years.
        directory_lpm : str
            Directory for LPM parameter files.
        """
        parameter_values = {"mu": mu, "sigma": sigma}
        parameter_units = {"mu": "year", "sigma": "year"}
        super().__init__("ig", parameter_values, parameter_units, directory_lpm)

    def _scipy_params(self):
        """Translate the current physical ``mu`` and ``sigma`` for SciPy."""
        shape, scale = scipy_params_from_mean_std(self.p["mu"], self.p["sigma"])
        return (shape,), 0, scale

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Return the age below which each requested water fraction lies."""
        return inverse_gaussian_quantiles(
            self._validated_probabilities(p), self._scipy_params()
        )

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Return cumulative water and cumulative age-weighted water through ``t``."""
        return cdf_and_partial_first_moment_from_mean_std(
            t,
            self.p["mu"],
            self.p["sigma"],
        )
