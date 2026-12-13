# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines the general partial-exponential groundwater-age model for
# a well sampling one finite vertical interval of an exponential aquifer.

"""Represent a finite sampled interval of an exponential aquifer.

The partial exponential model (PEM) starts from an aquifer whose complete age
distribution is exponential with turnover time ``tau_aq``. A well samples only
the ages between the top and bottom of its screened interval. In the standard
PEM notation those limits are described by ``n1`` and ``n2``.

PyAges exposes ``n_delta = n2 - n1`` instead of ``n2``. Requiring ``n1 >= 1``
and ``n_delta > 0`` guarantees ``n2 > n1`` for every independently proposed
calibration state, without hiding a cross-parameter validity constraint.
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.stats import truncexpon

from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models.exponential import _exponential_first_moment_remainder


@register_lpm("pem")
class PartialExponentialLpm(LpmScipy):
    """Describe ages from a finite screened interval of an exponential aquifer."""

    scipy_dist = truncexpon

    def __init__(
        self,
        tau_aq: float = 20.0,
        n1: float = 1.25,
        n_delta: float = 2.75,
        directory_lpm=None,
    ) -> None:
        """Initialize a general partial-exponential transit-time distribution.

        Parameters
        ----------
        tau_aq : float
            Mean age, or turnover time, of the complete exponential aquifer in
            years.
        n1 : float
            Dimensionless upper-screen geometry factor ``H / (H - z1)``. It
            must be at least one.
        n_delta : float
            Strictly positive difference ``n2 - n1``, where
            ``n2 = H / (H - z2)`` describes the lower screen boundary.
        directory_lpm : str or pathlib.Path
            Root containing ``pem/params.yaml``.
        """
        parameter_values = {
            "tau_aq": tau_aq,
            "n1": n1,
            "n_delta": n_delta,
        }
        parameter_units = {
            "tau_aq": "year",
            "n1": "dimensionless",
            "n_delta": "dimensionless",
        }
        super().__init__("pem", parameter_values, parameter_units, directory_lpm)

    def _physical_parameters(self) -> tuple[float, float, float]:
        """Return checked ``tau_aq``, ``n1``, and derived ``n2`` values."""
        tau_aq = float(self.p["tau_aq"])
        n1 = float(self.p["n1"])
        n_delta = float(self.p["n_delta"])
        if not np.isfinite(tau_aq) or tau_aq <= 0.0:
            raise ValueError(
                f"PEM aquifer turnover time must be positive and finite, got {tau_aq}"
            )
        if not np.isfinite(n1) or n1 < 1.0:
            raise ValueError(f"PEM n1 must be finite and at least one, got {n1}")
        if not np.isfinite(n_delta) or n_delta <= 0.0:
            raise ValueError(f"PEM n_delta must be positive and finite, got {n_delta}")
        return tau_aq, n1, n1 + n_delta

    def support_bounds(self) -> tuple[float, float]:
        """Return the youngest and oldest ages captured by the screen."""
        tau_aq, n1, n2 = self._physical_parameters()
        return tau_aq * np.log(n1), tau_aq * np.log(n2)

    def _scipy_params(self):
        """Map the physical PEM geometry to SciPy's truncated exponential."""
        tau_aq, n1, n2 = self._physical_parameters()
        lower = tau_aq * np.log(n1)
        reduced_width = np.log(n2 / n1)
        return (reduced_width,), lower, tau_aq

    def cdf_and_partial_first_moment(
        self,
        t: npt.ArrayLike,
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return exact cumulative mass and age-weighted cumulative mass."""
        tau_aq, n1, n2 = self._physical_parameters()
        lower = tau_aq * np.log(n1)
        reduced_width = np.log(n2 / n1)
        upper = lower + tau_aq * reduced_width
        normalization = -np.expm1(-reduced_width)

        values = np.asarray(t, dtype=float)
        clipped = np.clip(values, lower, upper)
        reduced_age = (clipped - lower) / tau_aq
        cdf = np.clip(-np.expm1(-reduced_age) / normalization, 0.0, 1.0)
        remainder = _exponential_first_moment_remainder(reduced_age)
        first_moment = lower * cdf + tau_aq * remainder / normalization
        first_moment = np.maximum(first_moment, 0.0)
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment
