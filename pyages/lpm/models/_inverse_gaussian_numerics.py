# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file computes inverse-Gaussian ages from requested probabilities for both
# shifted and unshifted models. It uses SciPy when possible and a bounded root
# search for extreme probabilities, returning finite quantiles without changing
# the analytical formulas used by convolution.

"""Find reliable percentile ages for the two inverse-Gaussian LPMs.

SciPy normally answers questions such as "below which age lies 99% of the
water?" directly. For some extreme probabilities and parameter combinations,
that calculation may return infinity even though the requested interior
percentile is finite. This module detects that case and finds the age by
searching the CDF instead.

Only percentile calculation uses this fallback. Continuous tracer convolution
still uses the analytical inverse-Gaussian formulas in the model modules.
"""

import warnings

import numpy as np
from scipy.optimize import brentq
from scipy.stats import invgauss


def inverse_gaussian_quantiles(
    probabilities: np.ndarray,
    scipy_params: tuple[tuple, float, float],
):
    """Return percentile ages, repairing non-finite interior SciPy answers."""
    args, loc, scale = scipy_params
    flat_probabilities = probabilities.reshape(-1)
    quantiles = np.empty_like(flat_probabilities)

    lower_endpoint = flat_probabilities == 0.0
    upper_endpoint = flat_probabilities == 1.0
    interior = ~(lower_endpoint | upper_endpoint)
    quantiles[lower_endpoint] = loc
    quantiles[upper_endpoint] = np.inf

    if np.any(interior):
        interior_probabilities = flat_probabilities[interior]
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore",
                message=".*inverse_gaussian_distribution.*",
                category=RuntimeWarning,
            )
            interior_quantiles = np.asarray(
                invgauss.ppf(
                    interior_probabilities,
                    *args,
                    loc=loc,
                    scale=scale,
                ),
                dtype=float,
            )

        non_finite = ~np.isfinite(interior_quantiles)
        if np.any(non_finite):
            interior_quantiles[non_finite] = [
                _invert_cdf(float(probability), args, loc, scale)
                for probability in interior_probabilities[non_finite]
            ]
        quantiles[interior] = interior_quantiles

    if probabilities.ndim == 0:
        return float(quantiles[0])
    return quantiles.reshape(probabilities.shape)


def _invert_cdf(
    probability: float,
    args: tuple,
    loc: float,
    scale: float,
) -> float:
    """Find one percentile age by expanding an age interval, then refining it."""
    mean = float(np.asarray(invgauss.mean(*args, loc=loc, scale=scale), dtype=float))
    std = float(np.asarray(invgauss.std(*args, loc=loc, scale=scale), dtype=float))
    upper = loc + max(mean - loc, std, 1.0)

    while float(invgauss.cdf(upper, *args, loc=loc, scale=scale)) < probability:
        width = upper - loc
        if not np.isfinite(width) or width >= np.finfo(float).max / 2.0:
            raise RuntimeError(
                "Could not bracket an inverse-Gaussian quantile for "
                f"probability {probability}"
            )
        upper = loc + 2.0 * width

    root = brentq(
        lambda age: float(invgauss.cdf(age, *args, loc=loc, scale=scale)) - probability,
        loc,
        upper,
    )
    if isinstance(root, tuple):
        root = root[0]
    return float(root)


__all__ = ["inverse_gaussian_quantiles"]
