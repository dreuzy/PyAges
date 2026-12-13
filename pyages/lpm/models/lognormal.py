# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines a lognormal water-age model using physical mean and
# standard-deviation parameters rather than SciPy's logarithmic coordinates.

"""Represent positive, right-skewed water ages with a lognormal law.

``mu`` and ``sigma`` are the physical mean and standard deviation in years.
The implementation converts them to SciPy's logarithmic shape and scale only
internally. This keeps calibration results directly comparable with the
physical-moment parameterization of the inverse-Gaussian model.
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.special import ndtr
from scipy.stats import lognorm

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm


@register_lpm("lognormal")
class LognormalLpm(LpmScipy):
    """Describe positive water ages with physical mean and spread parameters."""

    scipy_dist = lognorm

    def __init__(
        self,
        mu: float = 20.0,
        sigma: float = 10.0,
        directory_lpm=None,
    ) -> None:
        """Initialize a lognormal transit-time distribution.

        Parameters
        ----------
        mu : float
            Physical mean transit time in years.
        sigma : float
            Physical standard deviation of transit time in years.
        directory_lpm : str or pathlib.Path
            Root containing ``lognormal/params.yaml``.
        """
        parameter_values = {"mu": mu, "sigma": sigma}
        parameter_units = {"mu": "year", "sigma": "year"}
        super().__init__(
            "lognormal",
            parameter_values,
            parameter_units,
            directory_lpm,
        )

    def _log_parameters(self) -> tuple[float, float]:
        """Return checked log-space shape and median scale."""
        mean = float(self.p["mu"])
        std = float(self.p["sigma"])
        if not np.isfinite(mean) or mean <= 0.0:
            raise ValueError(
                f"Lognormal physical mean must be positive and finite, got {mean}"
            )
        if not np.isfinite(std) or std <= 0.0:
            raise ValueError(
                "Lognormal physical standard deviation must be positive and "
                f"finite, got {std}"
            )

        log_variance = np.log1p((std / mean) ** 2)
        shape = float(np.sqrt(log_variance))
        median_scale = float(mean / np.exp(0.5 * log_variance))
        return shape, median_scale

    def _scipy_params(self):
        """Convert physical moments to SciPy lognormal shape and scale."""
        shape, median_scale = self._log_parameters()
        return (shape,), 0.0, median_scale

    def cdf_and_partial_first_moment(
        self,
        t: npt.ArrayLike,
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return exact cumulative mass and age-weighted cumulative mass."""
        shape, median_scale = self._log_parameters()
        values = np.asarray(t, dtype=float)
        cdf = np.zeros_like(values, dtype=float)
        first_moment = np.zeros_like(values, dtype=float)
        positive = values > 0.0
        if np.any(positive):
            with np.errstate(divide="ignore", invalid="ignore"):
                standardized = np.log(values[positive] / median_scale) / shape
            cdf[positive] = ndtr(standardized)
            first_moment[positive] = float(self.p["mu"]) * ndtr(standardized - shape)
        cdf[np.isnan(values)] = np.nan
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment
