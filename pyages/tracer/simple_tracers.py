# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file provides small tracer models that work without YAML or CSV files.
# They make the common tracer interface easier to understand and are also useful
# when a test needs a response whose expected value can be computed by hand.

"""Three tracers that can be understood without first reading a data file.

A *synthetic* tracer is not meant to represent a particular measured substance:
its concentration is supplied directly as a mathematical function. This file
contains three increasingly specialised cases:

``SyntheticTracer``
    uses any function supplied by the caller;
``ConstantTracer``
    always returns the same concentration;
``DecayTracer``
    starts from one concentration and decreases it according to a half-life.

All three answer the same central question as a tracer loaded from data:
"what concentration remains after water recharged on this date has travelled
for this many years?" They can therefore be used by the convolution code in
exactly the same way as a measured recharge chronicle.
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from pyages.tracer.decay import rate_from_half_life
from pyages.tracer.response_scale import uniform_response_scale


class SyntheticTracer:
    """Tracer whose response is given directly by a Python function.

    This is the most general of the three simple tracers. ``concentration_fn``
    receives the recharge date and the elapsed travel time (the water age), then
    returns the concentration observed after that journey.

    Examples
    --------
    Create a tracer with constant concentration::

        tracer = SyntheticTracer(concentration_fn=lambda recharge_date, age: 100.0)

    The response function may also depend on age::

        tracer = SyntheticTracer(
            name="decay_test",
            concentration_fn=lambda date, age: 100.0 * np.exp(-age / 20.0),
        )
    """

    def __init__(
        self,
        name: str = "synthetic",
        unit: str = "units",
        datemin: float = 1900.0,
        datemax: float = 2100.0,
        concentration_fn=None,
        convolution_dates=None,
        convolution_initial_bins: int = 64,
    ):
        """Initialize a synthetic tracer.

        Parameters
        ----------
        name : str
            Tracer identifier.
        unit : str
            Concentration units.
        datemin : float
            Minimum valid date.
        datemax : float
            Maximum valid date.
        concentration_fn : callable, optional
            Function ``(recharge_date, age) -> concentration``. If omitted, the
            concentration starts at 100 and decreases as
            ``100 * exp(-age / 20)``.
        convolution_dates : array-like, optional
            Known dates at which the response changes. The convolution can use
            these dates to place its calculation intervals more accurately.
        convolution_initial_bins : int
            Number of initial age intervals used when no known dates are
            supplied. More intervals give the later adaptive calculation a
            finer starting point.
        """
        self._name = name
        self._unit = unit
        self._datemin = datemin
        self._datemax = datemax
        self._fn = concentration_fn or (
            lambda d, t: 100.0 * np.exp(-np.asarray(t) / 20.0)
        )
        if convolution_dates is None:
            self._convolution_dates = None
        else:
            dates = np.asarray(convolution_dates, dtype=float)
            if dates.ndim != 1 or not np.all(np.isfinite(dates)):
                raise ValueError(
                    "convolution_dates must be a finite one-dimensional array"
                )
            self._convolution_dates = dates.copy()
            self._convolution_dates.setflags(write=False)
        if int(convolution_initial_bins) < 1:
            raise ValueError("convolution_initial_bins must be at least 1")
        self._convolution_initial_bins = int(convolution_initial_bins)

    @property
    def name(self) -> str:
        """Tracer identifier."""
        return self._name

    @property
    def unit(self) -> str:
        """Concentration units."""
        return self._unit

    @property
    def datemin(self) -> float:
        """Minimum valid date."""
        return self._datemin

    @property
    def datemax(self) -> float:
        """Maximum valid date."""
        return self._datemax

    @property
    def convolution_dates(self):
        """Return dates where the response may change, if they were supplied."""
        if self._convolution_dates is None:
            return None
        dates = self._convolution_dates.copy()
        dates.setflags(write=False)
        return dates

    @property
    def convolution_initial_bins(self) -> int:
        """Return the starting number of age intervals for convolution."""
        return self._convolution_initial_bins

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """Evaluate the supplied function for a recharge date and water age.

        For a sample collected in year 2010 containing 20-year-old water, the
        convolution calls this method with ``date=1990`` and ``time=20``.
        Arrays are also accepted so that many water ages can be evaluated at
        once.
        """
        return self._fn(date, time)

    def mean_value(self, date: float) -> float:
        """Return the common uniform response scale for ``date``."""
        return uniform_response_scale(self, date)

    def max_value(self) -> float:
        """Estimate a maximum from 101 water ages between zero and 100 years.

        This is a convenient diagnostic, not a mathematical guarantee: a custom
        function may reach a larger value between the sampled ages or beyond
        100 years.
        """
        ages = np.linspace(0.0, min(100.0, self.datemax - self.datemin), 101)
        values = self.get_concentration(self.datemax - ages, ages)
        return float(np.max(np.asarray(values, dtype=float)))


class ConstantTracer:
    """Simplest possible tracer: every water age has the same concentration.

    The recharge date and travel time are accepted for compatibility with the
    other tracers, but neither changes the result. This case is especially
    useful for checking that an LPM conserves a constant input.
    """

    def __init__(
        self,
        name: str = "constant",
        unit: str = "units",
        concentration: float = 100.0,
        datemin: float = -10000.0,
        datemax: float = 2100.0,
    ):
        """Initialize a constant tracer."""
        self._name = name
        self._unit = unit
        self._concentration = concentration
        self._datemin = datemin
        self._datemax = datemax

    @property
    def name(self) -> str:
        """Tracer identifier."""
        return self._name

    @property
    def unit(self) -> str:
        """Concentration units."""
        return self._unit

    @property
    def datemin(self) -> float:
        """Minimum valid date."""
        return self._datemin

    @property
    def datemax(self) -> float:
        """Maximum valid date."""
        return self._datemax

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """Return the same concentration for one age or an array of ages."""
        if isinstance(time, np.ndarray):
            return np.full_like(time, self._concentration, dtype=float)
        return self._concentration

    def mean_value(self, date: float) -> float:
        """Return the common uniform response scale for ``date``."""
        return uniform_response_scale(self, date)

    def max_value(self) -> float:
        """Return the constant concentration."""
        return float(self._concentration)

    @property
    def convolution_dates(self) -> None:
        """Return no particular dates because the concentration never changes."""
        return None

    @property
    def convolution_initial_bins(self) -> int:
        """Return one interval, which exactly represents a constant response."""
        return 1


class DecayTracer:
    """Tracer that isolates the effect of radioactive decay.

    Every parcel starts with ``initial_concentration``. After one half-life,
    half of that concentration remains; after two half-lives, one quarter
    remains. In formula form::

        concentration(age) = initial_concentration
                             * exp(-ln(2) * age / half_life)

    The recharge date does not change the result because this small model has
    no historical recharge chronicle.
    """

    def __init__(
        self,
        name: str = "decay",
        unit: str = "units",
        initial_concentration: float = 100.0,
        half_life: float = 5730.0,
        datemin: float = -10000.0,
        datemax: float = 2100.0,
    ):
        """Initialize a radioactive-decay tracer."""
        self._name = name
        self._unit = unit
        self._c0 = initial_concentration
        self._decay_rate = rate_from_half_life(half_life)
        self._datemin = datemin
        self._datemax = datemax

    @property
    def name(self) -> str:
        """Tracer identifier."""
        return self._name

    @property
    def unit(self) -> str:
        """Concentration units."""
        return self._unit

    @property
    def datemin(self) -> float:
        """Minimum valid date."""
        return self._datemin

    @property
    def datemax(self) -> float:
        """Maximum valid date."""
        return self._datemax

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """Return the concentration remaining after ``time`` years."""
        return self._c0 * np.exp(-self._decay_rate * np.asarray(time))

    def mean_value(self, date: float) -> float:
        """Return the common uniform response scale for ``date``."""
        return uniform_response_scale(self, date)

    def max_value(self) -> float:
        """Return the initial concentration."""
        return float(self._c0)

    @property
    def convolution_dates(self) -> None:
        """Return no dates because the smooth decay formula has no data points."""
        return None

    @property
    def convolution_initial_bins(self) -> int:
        """Return the starting 64 age intervals used for the smooth curve."""
        return 64


__all__ = ["ConstantTracer", "DecayTracer", "SyntheticTracer"]
