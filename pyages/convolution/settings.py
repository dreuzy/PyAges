# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines how closely the adaptive grid follows a tracer response and
# how much work it may spend before reporting that the requested resolution was
# not reached.

"""Configure adaptive tracer-grid preparation and continuous LPM integration.

Absolute and relative tolerances decide where a tracer response needs more
age-grid resolution. Maximum refinement depth and total grid size provide hard
resource limits. Separate curvature and floating-point controls govern how the
prepared grid is integrated against an LPM.

``ConvolutionSettings`` is immutable and validates all controls at construction.
If the requested accuracy cannot be reached within its limits, convolution code
raises an error instead of silently accepting an under-resolved response.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from numbers import Real
from typing import Literal

ConvolutionBackend = Literal["continuous", "legacy_tracerlpm_dm"]


@dataclass(frozen=True)
class ConvolutionSettings:
    r"""Accuracy and safety controls for continuous tracer convolution.

    The adaptive grid resolves the tracer response :math:`K(\tau)`, not the
    LPM probability density. A bin is accepted when the range of the left,
    midpoint, and right responses satisfies

    .. math::

       \Delta K \leq f_a\max(K_g,\epsilon) + f_r K_{\mathrm{local}}.

    ``absolute_tolerance_factor``, ``relative_tolerance``,
    ``max_subdivisions``, and ``max_bins`` control tracer-grid preparation.
    ``linear_curvature_factor`` and ``floating_weight_epsilon_factor`` control
    integration on the prepared grid. The response tolerances are intentionally
    shared by both stages.

    For example, if the largest response seen anywhere is ``100`` and the
    largest response in one bin is ``10``, the defaults accept a response range
    up to ``5e-4 * 100 + 2e-2 * 10 = 0.25`` in that bin. A larger range causes
    bisection.

    Parameters
    ----------
    absolute_tolerance_factor : float
        Global response-scale factor :math:`f_a`. The default is ``5e-4``.
    relative_tolerance : float
        Local response-scale factor :math:`f_r`. The default is ``2e-2``.
    linear_curvature_factor : float
        Fraction of the acceptance tolerance allowed for midpoint curvature
        before integration falls back to a midpoint contribution. The default
        is ``0.1``.
    max_subdivisions : int
        Maximum bisection depth per initial tracer interval. Exhaustion raises
        :class:`~pyages.convolution.errors.ConvolutionError`; it never silently
        accepts an unresolved bin.
    max_bins : int
        Hard upper bound on prepared bins, limiting memory and run time. The
        default is ``20_000``.
    floating_weight_epsilon_factor : float
        Multiplier of machine epsilon used to clip round-off-sized negative CDF
        differences or partial moments. Larger inconsistencies remain errors;
        the default multiplier is ``64``.
    integration_backend : {"continuous", "legacy_tracerlpm_dm"}
        Numerical convolution convention. The default retains PyAges's modern
        continuous calculation. The legacy value reproduces TracerLPM 1.1's
        dispersion-model loop when the LPM is inverse Gaussian.
    extended_history_tail_probability : float
        Probability omitted when an explicitly extended oldest history value
        requires a finite numerical age cap. It must lie strictly between zero
        and one; the default is ``1e-12``.

    Notes
    -----
    These settings are numerical controls, not physical model parameters and
    not a formal bound on total convolution error. Record non-default values
    and test sensitivity for publication calculations. The algorithm and its
    validation are described in ``docs/scientific-methods.md`` and
    ``docs/convolution-method-evolution-report.md``.

    Examples
    --------
    Tighten both response tolerances while keeping the safety limits explicit::

        settings = ConvolutionSettings(
            absolute_tolerance_factor=2.5e-4,
            relative_tolerance=1.0e-2,
            max_subdivisions=24,
            max_bins=40_000,
        )

    Pass this object as ``grid_settings`` to :class:`Convolution`. Smaller
    tolerances usually create more bins; they are not a direct bound on the
    final concentration error.
    """

    absolute_tolerance_factor: float = 5.0e-4
    relative_tolerance: float = 2.0e-2
    linear_curvature_factor: float = 0.1
    max_subdivisions: int = 20
    max_bins: int = 20_000
    floating_weight_epsilon_factor: float = 64.0
    integration_backend: ConvolutionBackend = "continuous"
    extended_history_tail_probability: float = 1.0e-12

    def __post_init__(self) -> None:
        """Reject non-finite, negative, or non-integral controls."""
        # Tolerance factors may be zero for strict experiments, but must be
        # genuine real numbers rather than booleans or coercible strings.
        for name in (
            "absolute_tolerance_factor",
            "relative_tolerance",
            "linear_curvature_factor",
            "floating_weight_epsilon_factor",
            "extended_history_tail_probability",
        ):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, Real):
                raise TypeError(f"{name} must be a real number")
            if not isfinite(value) or value < 0.0:
                raise ValueError(f"{name} must be finite and non-negative")
        if not 0.0 < self.extended_history_tail_probability < 1.0:
            raise ValueError(
                "extended_history_tail_probability must lie strictly between 0 and 1"
            )
        if self.integration_backend not in (
            "continuous",
            "legacy_tracerlpm_dm",
        ):
            raise ValueError(
                "integration_backend must be 'continuous' or 'legacy_tracerlpm_dm'"
            )
        # Booleans are integers in Python; reject them explicitly because they
        # are nonsensical resource limits.
        for name, minimum in (("max_subdivisions", 0), ("max_bins", 1)):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")


DEFAULT_CONVOLUTION_SETTINGS = ConvolutionSettings()

__all__ = [
    "ConvolutionBackend",
    "ConvolutionSettings",
    "DEFAULT_CONVOLUTION_SETTINGS",
]
