# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Define one common tracer scale for replacing a missing measurement error.

This scale is not an LPM convolution and is not a physical mean age. It samples
the complete possible recharge-date window uniformly, evaluates the tracer
response for water collected on the requested date, and averages the response
magnitudes. Its sole role is to provide a reproducible order of magnitude when
an observation table contains an error equal to zero.

Keeping the calculation here prevents each tracer class from giving a different
meaning to a method named ``mean_value``.
"""

from __future__ import annotations

import numpy as np

from pyages.tracer.protocols import ConvolutionTracerProtocol

DEFAULT_RESPONSE_SCALE_SAMPLES = 1_000


def _validated_window(
    tracer: ConvolutionTracerProtocol,
    date: float,
) -> tuple[float, float, float]:
    """Return checked sampling date and tracer date bounds."""
    if isinstance(date, bool):
        raise ValueError("sampling date must be a finite number")
    try:
        sampling_date = float(date)
        datemin = float(tracer.datemin)
        datemax = float(tracer.datemax)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "sampling date and tracer date bounds must be numeric"
        ) from exc
    if not np.all(np.isfinite([sampling_date, datemin, datemax])):
        raise ValueError("sampling date and tracer date bounds must be finite")
    if datemin > datemax:
        raise ValueError("tracer.datemin must not exceed tracer.datemax")
    if sampling_date < datemin:
        raise ValueError("sampling date must not precede tracer.datemin")
    return sampling_date, datemin, datemax


def _validated_sample_count(sample_count: int) -> int:
    """Return a strictly positive integer sampling resolution."""
    if isinstance(sample_count, bool) or not isinstance(sample_count, int):
        raise ValueError("sample_count must be a positive integer")
    if sample_count < 1:
        raise ValueError("sample_count must be a positive integer")
    return sample_count


def uniform_response_scale(
    tracer: ConvolutionTracerProtocol,
    date: float,
    *,
    sample_count: int = DEFAULT_RESPONSE_SCALE_SAMPLES,
) -> float:
    """Return a non-negative uniform-window response scale for one sample date.

    Recharge dates run from ``tracer.datemin`` up to the sampling date. Dates
    newer than ``tracer.datemax`` contribute zero, matching the finite-history
    boundary used by data-backed tracers. Absolute values make the result a
    usable uncertainty scale even for a study-specific signed response.
    """
    sampling_date, datemin, datemax = _validated_window(tracer, date)
    sample_count = _validated_sample_count(sample_count)

    maximum_age = sampling_date - datemin
    if maximum_age == 0.0:
        ages = np.asarray([0.0], dtype=float)
    else:
        ages = np.linspace(0.0, maximum_age, sample_count, endpoint=False)
    recharge_dates = sampling_date - ages
    supported = recharge_dates <= datemax
    values = np.zeros_like(ages, dtype=float)
    if np.any(supported):
        evaluated = np.asarray(
            tracer.get_concentration(recharge_dates[supported], ages[supported]),
            dtype=float,
        )
        try:
            values[supported] = np.broadcast_to(
                evaluated,
                recharge_dates[supported].shape,
            )
        except ValueError as exc:
            raise ValueError(
                "tracer response cannot be matched to the sampled recharge dates"
            ) from exc
    if not np.all(np.isfinite(values)):
        raise ValueError("tracer response scale requires finite concentrations")
    return float(np.mean(np.abs(values)))


__all__ = ["DEFAULT_RESPONSE_SCALE_SAMPLES", "uniform_response_scale"]
