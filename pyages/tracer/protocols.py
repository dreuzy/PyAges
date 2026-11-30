# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file lists the minimum questions that convolution must be able to ask any
# tracer, whether it reads field data or is defined by a simple formula.

"""State the minimum information needed to use a tracer in convolution.

Why this file is called ``protocols.py``
-----------------------------------------
Here a *protocol* is simply a checklist of required properties and methods. A
tracer is compatible when it can answer every item on the checklist; it does
not have to inherit from PyAges's data-backed :class:`Tracer` class.

The convolution calculation needs to ask:

* What is the tracer's name?
* Which recharge dates are covered?
* What concentration is carried by water recharged on a chosen date after a
  chosen travel time?
* Which dates or initial number of intervals should guide numerical
  integration?

This separation allows the same convolution code to use a tracer loaded from a
chronicle, a constant tracer, or a small formula used in an analytical test.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

import numpy as np
import numpy.typing as npt


@runtime_checkable
class ConvolutionTracerProtocol(Protocol):
    """Checklist that any tracer used by convolution must satisfy."""

    @property
    def name(self) -> str:
        """Tracer identifier (for example ``"cfc11"`` or ``"3H"``)."""
        ...

    @property
    def datemin(self) -> float:
        """Earliest recharge date for which the tracer response is defined."""
        ...

    @property
    def datemax(self) -> float:
        """Latest recharge date for which the tracer response is defined."""
        ...

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """Return concentration after water has travelled for ``time``.

        ``date`` is the date at which the water entered the system. ``time`` is
        its elapsed travel time or age. For a sample collected in 2010 from
        20-year-old water, convolution asks the tracer about recharge date 1990
        and elapsed time 20.
        """
        ...

    @property
    def convolution_dates(self) -> npt.NDArray[np.float64] | None:
        """Return known chronicle dates that should guide integration intervals.

        A formula-based tracer without special dates returns ``None``.
        """
        ...

    @property
    def convolution_initial_bins(self) -> int:
        """Return the starting interval count when no chronicle dates exist."""
        ...


@runtime_checkable
class BatchConvolutionTracerProtocol(ConvolutionTracerProtocol, Protocol):
    """Additional tracer information needed by an ordered tracer batch.

    A batch compares model units with observation units. Diagnostic summaries
    are deliberately absent: :func:`pyages.tracer.uniform_response_scale`
    derives the same uncertainty scale from every compatible tracer.
    """

    @property
    def unit(self) -> str:
        """Unit of the concentrations returned by this tracer."""
        ...


class TracerScientificSignatureProtocol(Protocol):
    """Minimum information exposed by a tracer's scientific identity card."""

    version: int

    @property
    def sha256(self) -> str:
        """Return a stable fingerprint of all response-defining information."""
        ...


@runtime_checkable
class CalibrationTracerProtocol(BatchConvolutionTracerProtocol, Protocol):
    """Tracer checklist used when a calculation will be calibrated.

    Convolution only needs concentrations.  Calibration additionally persists
    an identity for the exact scientific response so independently prepared
    chains cannot silently combine different tracer definitions.
    """

    def scientific_signature(self) -> TracerScientificSignatureProtocol:
        """Return the stable scientific identity of this tracer."""
        ...


__all__ = [
    "BatchConvolutionTracerProtocol",
    "CalibrationTracerProtocol",
    "ConvolutionTracerProtocol",
    "TracerScientificSignatureProtocol",
]
