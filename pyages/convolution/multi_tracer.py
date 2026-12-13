# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file binds an ordered set of tracers to their sampling dates. It delegates
# every numerical calculation to ``Convolution`` and keeps names, units, dates,
# and output order attached at the collection boundary.

"""Apply one water-age model to several tracer/date observations.

One :class:`Convolution` is created per input position. Repeated tracer names
may share one loaded recharge history while retaining distinct sampling dates.
The class then returns either a plain ordered list, a unit-aware
``Concentrations`` object, or a small DataFrame.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, TextIO, overload

import numpy as np
import pandas as pd

from pyages.concentrations import Concentrations
from pyages.concentrations.schema import tracer_date_key
from pyages.config.runtime import DisplayOptions
from pyages.convolution.convolution import Convolution
from pyages.convolution.settings import ConvolutionSettings
from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.tracer.factory import build_tracer
from pyages.tracer.protocols import BatchConvolutionTracerProtocol
from pyages.tracer.response_scale import uniform_response_scale

if TYPE_CHECKING:
    from pyages.lpm.core.lpm_base import LpmBase


class ConvolutionTracers:
    """Keep several tracer/date convolutions in one stable order.

    The order supplied at construction is preserved in every list or tabular
    result. Each tracer owns its own :class:`Convolution`, including its
    observation date, prepared grid, and latest diagnostics.

    Examples
    --------
    Bind CFC-11 to 2010 and SF6 to 2012, then retain units and dates in the
    result::

        from pyages.convolution import ConvolutionTracers
        from pyages.lpm import build_lpm

        tracers = ConvolutionTracers(
            names=["cfc11", "sf6"],
            date=[2010.0, 2012.0],
        )
        predictions = tracers.convolve(
            build_lpm("exp"),
            return_type="concentrations",
        )

    The two predictions remain in CFC-11, SF6 order.
    """

    def __init__(
        self,
        names: Iterable[str] | None = None,
        date: float | Iterable[float] = 2010,
        tracer_data_dir: str | Path | None = None,
        grid_settings: ConvolutionSettings | None = None,
    ) -> None:
        """Load named tracers and bind each one to its sampling date.

        A scalar ``date`` is broadcast to all tracers. An iterable must contain
        exactly one date per name so that no tracer/date association can be
        silently dropped.

        Parameters
        ----------
        names : iterable of str, optional
            Catalogue names in desired output order. The default is
            ``["cfc11", "kr85"]``.
        date : float or iterable of float
            One shared observation date or one date per name.
        tracer_data_dir : str or pathlib.Path, optional
            Alternative root containing tracer definitions and recharge data.
        grid_settings : ConvolutionSettings, optional
            Shared numerical controls passed to every evaluator.
        """
        names = list(names) if names is not None else ["cfc11", "kr85"]
        dates = self._normalize_dates(date, len(names))
        # Temporal datasets commonly repeat one tracer at many observation
        # dates. Its recharge history is date-independent, so load each named
        # tracer once and bind that same read-only input to the dated
        # Convolution evaluators below.
        tracers_by_name: dict[str, BatchConvolutionTracerProtocol] = {}
        tracers: list[BatchConvolutionTracerProtocol] = []
        for name in names:
            tracer = tracers_by_name.get(name)
            if tracer is None:
                tracer = build_tracer(name, directory=tracer_data_dir)
                tracers_by_name[name] = tracer
            tracers.append(tracer)
        self._bind_tracers(tracers, dates, grid_settings)

    @classmethod
    def from_tracers(
        cls,
        tracers: Iterable[BatchConvolutionTracerProtocol],
        *,
        date: float | Iterable[float] = 2010,
        grid_settings: ConvolutionSettings | None = None,
    ) -> ConvolutionTracers:
        """Bind already constructed tracers to their sampling dates.

        Named construction is convenient for independent YAML-backed tracers.
        Coupled responses such as tritium and tritiogenic helium must first be
        constructed together so they share one recharge history. This method
        accepts those objects without trying to reload them by name.

        A scalar ``date`` is broadcast; otherwise the date sequence must match
        the tracer count exactly. At least one tracer is required.

        Parameters
        ----------
        tracers : iterable of BatchConvolutionTracerProtocol
            Constructed tracer responses in desired output order.
        date : float or iterable of float
            One shared observation date or one date per tracer.
        grid_settings : ConvolutionSettings, optional
            Shared numerical controls passed to every evaluator.

        Returns
        -------
        ConvolutionTracers
            New ordered collection using the supplied tracer objects directly.

        Raises
        ------
        ValueError
            If no tracer is supplied or the number of dates does not match.
        TypeError
            If an item does not satisfy the batch convolution tracer protocol.
        """
        items = list(tracers)
        if not items:
            raise ValueError("At least one tracer object is required")
        for index, tracer in enumerate(items):
            if not isinstance(tracer, BatchConvolutionTracerProtocol):
                raise TypeError(
                    f"Tracer object at position {index} does not satisfy the "
                    "batch convolution tracer protocol"
                )
        dates = cls._normalize_dates(date, len(items))
        instance = object.__new__(cls)
        instance._bind_tracers(items, dates, grid_settings)
        return instance

    def _bind_tracers(
        self,
        tracers: list[BatchConvolutionTracerProtocol],
        dates: list[float],
        grid_settings: ConvolutionSettings | None,
    ) -> None:
        """Create one dated convolution for every tracer in caller order."""
        self._tracers = tracers
        self.convolutions: list[Convolution] = [
            Convolution(
                tracer,
                date=tracer_date,
                grid_settings=grid_settings,
            )
            for tracer, tracer_date in zip(tracers, dates, strict=True)
        ]

    @staticmethod
    def _normalize_dates(date: float | Iterable[float], size: int) -> list[float]:
        """Broadcast a scalar date or validate a one-to-one date sequence."""

        def validated_date(value: Any) -> float:
            if isinstance(value, (bool, str, bytes)):
                raise ValueError("observation date must be a finite numeric value")
            try:
                numeric = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    "observation date must be a finite numeric value"
                ) from exc
            if not np.isfinite(numeric):
                raise ValueError("observation date must be a finite numeric value")
            return numeric

        if not isinstance(date, Iterable):
            return [validated_date(date)] * size
        if isinstance(date, (str, bytes)):
            raise ValueError("observation date must be a finite numeric value")
        dates = [validated_date(value) for value in date]
        if len(dates) != size:
            raise ValueError(f"Expected {size} tracer dates, received {len(dates)}")
        return dates

    def display(self, display_options: DisplayOptions) -> None:
        """Run the optional display diagnostic of every bound tracer."""
        for tracer in self._tracers:
            display_method = getattr(tracer, "display", None)
            if not callable(display_method):
                raise TypeError(
                    f"Tracer {tracer.name!r} does not provide the optional "
                    "display() diagnostic"
                )
            display_method(display_options)

    def write_name(self, file: TextIO) -> None:
        r"""Write one tab-separated ``tracers`` header in collection order.

        Names ``cfc11`` and ``sf6`` produce ``tracers\tcfc11\tsf6`` followed by
        a newline.
        """
        file.write("tracers")
        for name in self.tracer_names():
            file.write("\t")
            file.write(name)
        file.write("\n")

    def tracer_names(self) -> list[str]:
        """Return tracer names in convolution order."""
        return [tracer.name for tracer in self._tracers]

    def tracer_date_keys(self) -> list[str]:
        """Return canonical tracer/date keys in convolution order."""
        return [
            tracer_date_key(tracer.name, convolution.date)
            for tracer, convolution in zip(
                self._tracers, self.convolutions, strict=True
            )
        ]

    def response_scales_at_sampling_dates(self) -> list[float]:
        """Return one uniform-age response scale per tracer/date pair.

        This is an uncertainty fallback, not an LPM convolution or a physical
        mean age. The same helper evaluates every tracer, including
        study-defined objects that expose no diagnostic ``mean_value`` method.
        """
        return [
            uniform_response_scale(tracer, convolution.date)
            for tracer, convolution in zip(
                self._tracers, self.convolutions, strict=True
            )
        ]

    def mean_values_at_sampling_dates(self) -> list[float]:
        """Return response scales under the historical method name.

        New code should use :meth:`response_scales_at_sampling_dates`. Keeping
        this forwarding method avoids breaking existing analysis scripts while
        giving both paths the same precise calculation.
        """
        return self.response_scales_at_sampling_dates()

    def prepare(self, lpm: LpmBase | None = None) -> None:
        """Eagerly prepare only the grids needed by ``lpm``.

        Point-mass strategies perform direct tracer lookups and need no grid.
        With ``lpm=None``, all grids are prepared for callers that want to pay
        the tracer-grid cost before a calibration loop. A continuous or
        piecewise-uniform LPM prepares the state its later evaluations reuse. A
        generic mixture is prepared conservatively because one of its children
        may require a grid.
        """
        if lpm is not None and lpm.convolution_strategy not in {
            ConvolutionStrategy.CONTINUOUS,
            ConvolutionStrategy.MIXED_DIRAC_CONTINUOUS,
            ConvolutionStrategy.PIECEWISE_UNIFORM,
            ConvolutionStrategy.MIXTURE,
        }:
            return
        for convolution in self.convolutions:
            convolution.prepare(lpm)

    def clone_prepared(self) -> ConvolutionTracers:
        """Return fresh convolution evaluators over the same prepared inputs.

        Tracer histories and immutable prepared grids are shared because they
        define the common scientific target. The collection, every
        :class:`Convolution`, and their mutable diagnostics are new objects.
        This is the safe boundary used to give each calibration chain private
        runtime state without repeating tracer I/O and grid construction.
        """
        clone = object.__new__(ConvolutionTracers)
        clone._tracers = list(self._tracers)
        clone.convolutions = [
            convolution.clone_prepared() for convolution in self.convolutions
        ]
        return clone

    def units(self) -> list[str]:
        """Return tracer units in convolution order."""
        return [tracer.unit for tracer in self._tracers]

    def validate_observation_units(self, observations: Concentrations) -> None:
        """Require exact agreement between observed and modeled tracer units."""
        expected_units = dict(zip(self.tracer_names(), self.units(), strict=True))
        observations.require_matching_units(expected_units)

    @overload
    def convolve(
        self,
        lpm: LpmBase,
        return_type: Literal["array"] = "array",
    ) -> list[float]: ...

    @overload
    def convolve(
        self,
        lpm: LpmBase,
        return_type: Literal["concentrations"],
    ) -> Concentrations: ...

    @overload
    def convolve(
        self,
        lpm: LpmBase,
        return_type: Literal["dataframe"],
    ) -> pd.DataFrame: ...

    def convolve(
        self,
        lpm: LpmBase,
        return_type: Literal["array", "concentrations", "dataframe"] = "array",
    ) -> list[float] | Concentrations | pd.DataFrame:
        """Convolve one LPM with every tracer at its configured date.

        Numerical evaluation always follows construction order. ``return_type``
        is validated before any convolution starts, avoiding partially updated
        grids or diagnostics for an invalid output request.

        Parameters
        ----------
        lpm : LpmBase
            Water-age probability model applied to every tracer.
        return_type : str
            ``"array"`` returns only the ordered concentration values.
            ``"concentrations"`` also retains tracer units and sampling dates.
            ``"dataframe"`` returns the ``element`` and ``concentration``
            columns without units or dates.

        Returns
        -------
        list[float] | Concentrations | pd.DataFrame
            Convolution results in the requested format.

        Raises
        ------
        ValueError
            If ``return_type`` is not recognized.
        """
        if return_type not in {"array", "concentrations", "dataframe"}:
            raise ValueError(f"Unknown return_type: {return_type}")

        values = [convolution.convolve(lpm) for convolution in self.convolutions]

        if return_type == "array":
            return values
        if return_type == "concentrations":
            frame = pd.DataFrame(
                {
                    "element": self.tracer_names(),
                    "concentration": values,
                    "unit": self.units(),
                    "date": [convolution.date for convolution in self.convolutions],
                },
                columns=pd.Index(["element", "concentration", "unit", "date"]),
            )
            return Concentrations.from_dataframe(frame)
        return pd.DataFrame(
            {
                "element": self.tracer_names(),
                "concentration": values,
            },
            columns=pd.Index(["element", "concentration"]),
        )

    def convolve_date_range(
        self,
        lpm: LpmBase,
        date1: float,
        date2: float,
        *,
        resolution: int = 50,
    ) -> dict[str, pd.DataFrame]:
        """Evaluate every tracer on the same inclusive date interval.

        This is a diagnostic trajectory independent of the sampling dates bound
        at construction. Each underlying evaluator restores its original date
        and cache state after producing the range.

        Parameters
        ----------
        lpm : LpmBase
            Water-age probability model used for every tracer and date.
        date1 : float
            Start date (year).
        date2 : float
            End date (year).
        resolution : int
            Number of equal intervals, shared by every tracer.

        Returns
        -------
        dict[str, pd.DataFrame]
            Mapping from each unique tracer name to its date/concentration
            table. ``resolution`` intervals produce ``resolution + 1`` rows.

        Raises
        ------
        ValueError
            If a tracer name occurs more than once, because a name-keyed
            dictionary cannot represent duplicate entries without data loss.
        """
        counts = Counter(self.tracer_names())
        # A name-keyed result cannot retain two series with the same name.
        # Reject that ambiguity before any (potentially expensive) convolution.
        duplicates = sorted(name for name, count in counts.items() if count > 1)
        if duplicates:
            raise ValueError(
                "convolve_date_range requires unique tracer names; duplicates: "
                + ", ".join(duplicates)
            )
        return {
            tracer.name: convolution.convolve_date_range(
                lpm,
                date1,
                date2,
                resolution=resolution,
            )
            for tracer, convolution in zip(
                self._tracers, self.convolutions, strict=True
            )
        }


__all__ = ["ConvolutionTracers"]
