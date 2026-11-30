# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file lets an LPM reuse trusted probability calculations from SciPy while
# keeping parameter names that make sense scientifically in PyAges.

"""Translate between readable LPM parameters and SciPy distributions.

SciPy already knows how to calculate densities, cumulative probabilities,
quantiles, means, and variances for many probability laws. PyAges reuses those
calculations instead of rewriting them for every LPM.

The difficulty is vocabulary. A hydrologist may describe an inverse-Gaussian
LPM by a mean and standard deviation in years, while SciPy asks for abstract
``shape``, ``loc``, and ``scale`` values. Each concrete model therefore provides
one small translation through ``_scipy_params()``. ``LpmScipy`` then asks SciPy
the standard probability questions on its behalf.

For the shifted exponential model, the translation is especially simple:

* PyAges ``shift`` becomes SciPy ``loc``;
* PyAges ``mu`` becomes SciPy ``scale``;
* no additional shape parameter is needed.

This shared layer is used by the exponential, partial-exponential, lognormal,
gamma, generalized-gamma, bounded-beta, uniform, Weibull, and inverse-Gaussian
families. Calculations specific to tracer convolution remain in each
scientific model because SciPy does not know the needs of the PyAges
convolution engine.
"""

import abc

import numpy as np
import numpy.typing as npt
from scipy.stats import rv_continuous

from pyages.lpm.core.lpm_base import LpmBase


class LpmScipy(LpmBase):
    """Supply common LPM statistics by asking a matching SciPy distribution.

    A concrete model chooses the SciPy probability family and explains how its
    readable parameters map to SciPy inputs. This class then provides ``pdf``,
    ``cdf``, quantiles, mean, and standard deviation in a consistent way.

    Attributes
    ----------
    scipy_dist : scipy.stats.rv_continuous
        Continuous distribution generator used for every delegated operation.

    Notes
    -----
    External packages should import this class from :mod:`pyages.lpm`, not from
    its implementation module below ``pyages.lpm.core``.
    """

    scipy_dist: rv_continuous  # Set by every concrete subclass.

    @abc.abstractmethod
    def _scipy_params(self) -> tuple[tuple, float, float]:
        """Translate current scientific parameters into SciPy's vocabulary.

        Returns
        -------
        tuple
            ``(args, loc, scale)`` where ``args`` contains zero or more shape
            values, ``loc`` is the location in years, and ``scale`` is the
            strictly positive scale in years expected by :attr:`scipy_dist`.

        Notes
        -----
        Implementations read :attr:`~LpmBase.p`. The shared code cannot guess
        whether a model's ``mu`` means a mean, a scale, or something else, so
        the concrete scientific model must state that relationship explicitly.
        """
        raise NotImplementedError

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the probability density at transit times in years.

        The method accepts either one age or a table of ages and gives SciPy the
        same arrangement. A valid transit-time model returns a finite,
        non-negative density, in inverse years, over the ages used by PyAges.
        """
        args, loc, scale = self._scipy_params()
        return self.scipy_dist.pdf(t, *args, loc=loc, scale=scale)

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the cumulative distribution at transit times in years.

        The returned probabilities have the same arrangement as ``t`` and lie
        between zero and one. :func:`pyages.lpm.checks.check_lpm` can verify
        these shared numerical rules.
        """
        args, loc, scale = self._scipy_params()
        return self.scipy_dist.cdf(t, *args, loc=loc, scale=scale)

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate transit-time quantiles for probabilities in ``[0, 1]``.

        Values must be ordinary finite probabilities between zero and one.
        SciPy then finds the corresponding ages using the current shape,
        location, and scale parameters. A distribution with no maximum age may
        return infinity for probability one.
        """
        args, loc, scale = self._scipy_params()
        probabilities = self._validated_probabilities(p)
        return self.scipy_dist.ppf(probabilities, *args, loc=loc, scale=scale)

    def mean(self) -> float:
        """Return the finite, non-negative mean of the distribution.

        SciPy's value is returned without changing its sign. A negative or
        non-finite mean does not satisfy PyAges's rule that transit times must
        be non-negative and is rejected explicitly.
        """
        args, loc, scale = self._scipy_params()
        raw_mean = self.scipy_dist.stats(*args, loc=loc, scale=scale, moments="m")
        if isinstance(raw_mean, tuple):
            raise TypeError("SciPy returned several statistics for one requested mean")
        mean = float(np.asarray(raw_mean, dtype=float))
        if not np.isfinite(mean) or mean < 0.0:
            raise ValueError(
                f"SciPy-backed LPM '{self.name}' must have a finite, "
                f"non-negative mean, got {mean}"
            )
        return mean

    def std(self) -> float:
        """Return the finite, non-negative standard deviation in years.

        SciPy supplies the variance for the current parameterization. PyAges
        checks it before taking the square root. This produces a clear error at
        the model calculation instead of letting an invalid ``nan`` value enter
        tracer calculations or calibration reports.

        Raises
        ------
        TypeError
            If SciPy unexpectedly returns several values for one statistic.
        ValueError
            If the variance is negative or non-finite.
        """
        args, loc, scale = self._scipy_params()
        raw_variance = self.scipy_dist.stats(*args, loc=loc, scale=scale, moments="v")
        if isinstance(raw_variance, tuple):
            raise TypeError(
                "SciPy returned several statistics for one requested variance"
            )
        variance = float(np.asarray(raw_variance, dtype=float))
        if not np.isfinite(variance) or variance < 0.0:
            raise ValueError(
                f"SciPy-backed LPM '{self.name}' must have a finite, "
                f"non-negative variance, got {variance}"
            )
        return float(np.sqrt(variance))
