# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file gives grid preparation and integration one failure type. Callers can
# distinguish an invalid numerical contract from ordinary finite-history
# truncation, which is reported through ``window_mass`` rather than an error.

"""Report invalid inputs and unmet numerical contracts during convolution."""


class ConvolutionError(Exception):
    """Signal that a tracer, LPM, or grid cannot be convolved safely.

    Examples include a non-monotonic LPM CDF, a non-finite tracer response, or
    adaptive refinement that exceeds its configured limit. An LPM tail older
    than the tracer history is valid and does not raise this exception.
    """


__all__ = ["ConvolutionError"]
