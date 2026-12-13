# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file turns one tracer's YAML description and optional recharge history
# into the concentration response used by the LPM convolution.

"""Load one environmental tracer and calculate its response through time.

For a tracer named ``cfc11``, this module reads::

    <tracer data directory>/cfc11/cfc11.yaml
    <tracer data directory>/cfc11/recharge.csv   # when the YAML requests it

The CSV describes the concentration entering the groundwater at recharge. The
class can then account for what happens while the water travels: some tracer may
decay and some may be produced underground. Its central calculation is thus::

    final concentration = surviving recharge concentration
                          + concentration produced during travel

The first argument of :meth:`Tracer.get_concentration` is always the **recharge
date**, not the sampling date. If a sample collected in 2010 contains water aged
20 years, the calculation uses ``date=1990`` and ``time=20``.

The filename reflects this practical role: unlike ``simple_tracers.py``, this
module constructs a tracer from YAML and CSV data. New user code should normally
use :func:`pyages.tracer.build_tracer` rather than importing this module
directly.
"""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
import pandas as pd
from scipy import interpolate

import pyages.tracer.errors as _tracer_errors
from pyages._plotting import create_figure, finalize_figure
from pyages.config.runtime import DisplayOptions
from pyages.tracer._recharge_history import load_recharge_history
from pyages.tracer.config import (
    ChronicleOldestPolicy,
    ChronicleSampling,
    TracerQualification,
    load_tracer_config,
    qualification_is_recommended,
)
from pyages.tracer.decay import half_life_from_rate
from pyages.tracer.response_scale import uniform_response_scale

if TYPE_CHECKING:
    from pyages.tracer.extensions import TracerProvenance

TRACER_SCIENTIFIC_SIGNATURE_VERSION = 2


def _finite_float_hex(value: object, *, context: str) -> str:
    """Convert one number to an exact, stable text representation.

    Ordinary decimal text may round a floating-point value. The hexadecimal
    form used here preserves its exact in-memory value so that two scientific
    signatures can be compared without an accidental rounding difference.
    """
    try:
        numeric = float(cast(Any, value))
    except (TypeError, ValueError) as exc:
        raise _tracer_errors.TracerDataError(f"{context} must be numeric") from exc
    if not np.isfinite(numeric):
        raise _tracer_errors.TracerDataError(f"{context} must be finite")
    return numeric.hex()


def _scientific_array_digest(values: np.ndarray) -> tuple[int, str]:
    """Return the length and a compact fingerprint of a numeric series.

    The fingerprint (a SHA-256 digest) changes if a date or concentration
    changes. It lets a result record which data were used without copying the
    complete recharge chronicle into that result.
    """
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or not np.all(np.isfinite(array)):
        raise _tracer_errors.TracerDataError(
            "effective recharge chronicles must be finite vectors"
        )
    canonical = np.ascontiguousarray(array, dtype="<f8")
    digest = hashlib.sha256()
    digest.update(str(canonical.size).encode("ascii"))
    digest.update(b"\0")
    digest.update(canonical.tobytes(order="C"))
    return canonical.size, digest.hexdigest()


@dataclass(frozen=True)
class TracerScientificSignature:
    """Scientific identity card for the tracer actually used in a calculation.

    This object records the values that can change the calculated response:
    tracer name and unit, recharge mode, date range, decay or production rates,
    and fingerprints of the recharge data. File paths, comments and YAML/CSV
    formatting are deliberately excluded because changing them does not change
    the science.

    ``version`` states how this identity card was assembled. It can be increased
    in the future if the definition changes.
    """

    version: int
    name: str
    unit: str
    recharge_mode: str
    recharge_constant_hex: str | None
    production_rate_hex: str | None
    decay_rate_hex: str | None
    datemin_hex: str
    datemax_hex: str
    chronicle_size: int
    chronicle_dates_sha256: str | None
    chronicle_values_sha256: str | None
    chronicle_sampling: ChronicleSampling
    outside_oldest: ChronicleOldestPolicy

    @property
    def sha256(self) -> str:
        """Return one compact fingerprint for the complete identity card."""
        serialized = json.dumps(
            asdict(self),
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return hashlib.sha256(serialized).hexdigest()


class Tracer:
    """Environmental tracer described by local YAML and optional CSV data.

    A tracer is a measurable substance whose concentration gives information
    about groundwater history. This class combines up to three contributions:

    1. the concentration present when the water entered the ground, supplied
       either as a constant or as a dated recharge chronicle;
    2. decay during the underground travel time;
    3. production underground during that same travel time (called
       ``geoproduction`` in the configuration).

    The class supplies this complete response to the LPM convolution. In normal
    use, prefer ``build_tracer("cfc11")``: the factory finds the appropriate
    data directory and then constructs this class.

    Attributes
    ----------
    name : str
        Tracer identifier, for example ``"cfc11"``, ``"kr85"`` or ``"3H"``.
    unit : str
        Unit in which concentration is expressed, such as ``"pptv"`` or
        ``"TU"``.
    datemin : float
        Earliest recharge date covered by the tracer data.
    datemax : float
        Latest recharge date covered by the tracer data.
    scientific_scope : dict or None
        Defensive copy of optional interpretation limits and sources recorded
        in the YAML definition.
    qualification : str or None
        Interpretation class such as ``qualified`` or ``idealized``. ``None``
        identifies a legacy or project file that does not declare one.

    Examples
    --------
        >>> from pathlib import Path
        >>> tracer_dir = Path("data_core/data_tracer")
        >>> tracer = Tracer(tracer_dir, name="cfc11")
        >>> print(tracer.name, tracer.unit)
        cfc11 pptv
        >>> concentration = tracer.get_concentration(date=1990.0, time=20.0)

    Notes
    -----
    In this example, water was recharged in 1990 and sampled after 20 years,
    hence in 2010. The files are read from ``cfc11/cfc11.yaml`` and, when the
    YAML selects a chronicle, ``cfc11/recharge.csv``.

    """

    def __init__(
        self,
        dir_tracer: Path | str,
        name: str = "",
        *,
        sampling: ChronicleSampling | None = None,
        outside_oldest: ChronicleOldestPolicy | None = None,
    ) -> None:
        """Build a tracer from its configuration and recharge data.

        For ``name="cfc11"``, ``dir_tracer`` designates the directory containing
        the ``cfc11`` folder, not that folder itself. Construction proceeds in
        three practical steps:

        1. read and validate ``cfc11/cfc11.yaml``;
        2. read ``cfc11/recharge.csv`` if a historical chronicle is requested;
        3. prepare linear interpolation between the dated CSV measurements.

        Parameters
        ----------
        dir_tracer : Path or str
            Directory containing the individual tracer folders.
            High-level callers normally use
            `pyages.config.paths.DIRECTORY_TRACER_DATA`.
        name : str
            Tracer name (e.g., 'cfc11', 'kr85', '3H')

        Raises
        ------
        _tracer_errors.TracerDataError
            If a required file cannot be read or its data cannot be interpreted.
        _tracer_errors.TracerConfigError
            If the configuration is incomplete or scientifically inconsistent.
        """
        root = Path(dir_tracer)
        config = load_tracer_config(root / name / f"{name}.yaml", name)

        selected_sampling = config.sampling if sampling is None else sampling
        if selected_sampling not in ("linear", "left_cell"):
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: sampling must be 'linear' or 'left_cell'"
            )
        selected_oldest = (
            config.outside_oldest if outside_oldest is None else outside_oldest
        )
        if selected_oldest not in ("zero", "extend_oldest"):
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: outside_oldest must be 'zero' or 'extend_oldest'"
            )

        self._data_directory = root
        self._provenance: TracerProvenance | None = None
        self._scientific_scope = deepcopy(config.scientific_scope)
        self._qualification: TracerQualification | None = config.qualification
        self.__name = name
        self.__unit = config.unit
        self.__recharge_constant = config.recharge_constant or 0.0
        self.__has_constant_recharge = config.recharge_constant is not None
        self.__has_chronicle = config.has_chronicle
        self.__geoproduction_enabled = config.production_rate is not None
        self.__geoproduction_rate = config.production_rate or 0.0
        self.__decay_enabled = config.decay_rate is not None
        self.__decay_rate = config.decay_rate or 0.0
        self.__chronicle_sampling: ChronicleSampling = selected_sampling
        self.__outside_oldest: ChronicleOldestPolicy = selected_oldest
        datemin = config.datemin
        datemax = config.datemax
        self.__recharge_chronicle_file: pd.DataFrame | None = None
        self.__recharge_chronicle_interp: interpolate.interp1d | None = None

        # A recharge chronicle is a two-column history: date of recharge, then
        # concentration entering the groundwater on that date.
        if self.__has_chronicle:
            recharge_file = root / name / "recharge.csv"
            # The shared loader ignores explanatory ``#`` lines, then checks
            # the canonical columns, finite values, and increasing unique dates.
            self.__recharge_chronicle_file = load_recharge_history(recharge_file)

            # Measurements generally exist only for selected years. Linear
            # interpolation estimates values on dates between two measurements.
            self.__recharge_chronicle_interp = interpolate.interp1d(
                self.__recharge_chronicle_file.iloc[:, 0],
                self.__recharge_chronicle_file.iloc[:, 1],
                kind="linear",
            )

            # The measured chronicle, rather than optional YAML dates, defines
            # the period on which historical recharge can be interpolated.
            datemin = float(self.__recharge_chronicle_file.iloc[:, 0].min())
            datemax = float(self.__recharge_chronicle_file.iloc[:, 0].max())

        # A tracer must state a usable date interval even when its recharge is
        # constant and therefore has no CSV chronicle.
        if datemin is None:
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: datemin not defined in configuration"
            )
        if datemax is None:
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: datemax not defined in configuration"
            )
        if datemin >= datemax:
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: datemin ({datemin}) must be less than datemax ({datemax})"
            )
        # From this point onward, callers can rely on both bounds being numbers.
        self.datemin = float(datemin)
        self.datemax = float(datemax)

    @property
    def unit(self) -> str:
        """Return the unit in which this tracer's concentration is expressed."""
        return self.__unit

    @property
    def chronicle_sampling(self) -> ChronicleSampling:
        """Return how dated recharge values are sampled between knots."""
        return self.__chronicle_sampling

    @property
    def outside_oldest(self) -> ChronicleOldestPolicy:
        """Return the response used before the oldest recharge-history date."""
        return self.__outside_oldest

    @property
    def extends_oldest(self) -> bool:
        """Whether the oldest recharge value continues into the remote past."""
        return self.__outside_oldest == "extend_oldest"

    @property
    def name(self) -> str:
        """Return the short tracer name used for its folder and configuration."""
        return self.__name

    @property
    def decay_rate(self) -> float | None:
        """Return the configured radioactive decay rate, if decay is enabled.

        The value is expressed in the inverse of the age unit used by the
        tracer.  Returning ``None`` distinguishes a stable tracer from a
        radioactive tracer whose rate happened to be inspected numerically.
        """
        return self.__decay_rate if self.__decay_enabled else None

    @property
    def decay_half_life(self) -> float | None:
        """Return the equivalent half-life of a radioactive tracer.

        Tracer YAML files may state either a half-life or a mean lifetime.  The
        loader first converts both conventions to one decay rate; this property
        converts that checked rate back to an equivalent half-life.  Coupled
        tracers can therefore reuse the source definition instead of copying a
        scientific constant into Python code.
        """
        if not self.__decay_enabled:
            return None
        return half_life_from_rate(self.__decay_rate)

    @property
    def tracer_data_directory(self) -> Path:
        """Return the directory that contains the individual tracer folders."""
        return self._data_directory

    @property
    def scientific_scope(self) -> dict[str, Any] | None:
        """Return a defensive copy of the YAML's interpretation limits.

        Definitions such as ``81Kr`` and ``36Cl_ideal`` use this optional block
        to state included processes, excluded corrections, and literature
        sources. It helps users interpret the response but does not alter its
        numerical formula. The exact YAML remains covered by the definition-file
        digest in :attr:`provenance`.
        """
        return deepcopy(self._scientific_scope)

    @property
    def qualification(self) -> TracerQualification | None:
        """Return the definition's declared scientific-use classification."""
        return self._qualification

    @property
    def is_recommended_for_age_inference(self) -> bool:
        """Return the catalogue recommendation derived from qualification."""
        return qualification_is_recommended(self._qualification)

    @property
    def provenance(self) -> TracerProvenance | None:
        """Explain where the factory found this tracer, when it built the object.

        ``None`` means that the class was constructed directly and therefore did
        not pass through the factory's data-source selection.
        """
        return self._provenance

    def _attach_provenance(self, provenance: TracerProvenance) -> None:
        """Record the factory's chosen data source without allowing replacement."""
        if self._provenance is not None and self._provenance != provenance:
            raise RuntimeError("Tracer provenance is already attached")
        self._provenance = provenance

    def scientific_signature(self) -> TracerScientificSignature:
        """Return the scientific identity card of the loaded tracer.

        The method uses values already held by this object. It does not reread
        the files: if a file is edited after construction, the signature still
        describes the data used by this particular object and its calculation.
        """
        chronicle_size = 0
        chronicle_dates_sha256 = None
        chronicle_values_sha256 = None
        if self.__has_chronicle:
            if self.__recharge_chronicle_file is None:
                raise _tracer_errors.TracerDataError(
                    "chronicle tracer has no loaded recharge data"
                )
            chronicle = self.__recharge_chronicle_file
            if chronicle.shape[1] < 2:
                raise _tracer_errors.TracerDataError(
                    "recharge chronicle must contain date and concentration columns"
                )
            date_size, chronicle_dates_sha256 = _scientific_array_digest(
                chronicle.iloc[:, 0].to_numpy(dtype=float)
            )
            value_size, chronicle_values_sha256 = _scientific_array_digest(
                chronicle.iloc[:, 1].to_numpy(dtype=float)
            )
            if date_size != value_size:
                raise _tracer_errors.TracerDataError(
                    "recharge chronicle date and concentration sizes differ"
                )
            chronicle_size = date_size
            recharge_mode = "chronicle"
            recharge_constant = None
        elif self.__has_constant_recharge:
            recharge_mode = "constant"
            recharge_constant = _finite_float_hex(
                self.__recharge_constant,
                context=f"constant recharge for tracer {self.__name}",
            )
        else:
            recharge_mode = "none"
            recharge_constant = None

        production_rate = (
            _finite_float_hex(
                self.__geoproduction_rate,
                context=f"production rate for tracer {self.__name}",
            )
            if self.__geoproduction_enabled
            else None
        )
        decay_rate = (
            _finite_float_hex(
                self.__decay_rate,
                context=f"decay rate for tracer {self.__name}",
            )
            if self.__decay_enabled
            else None
        )
        return TracerScientificSignature(
            version=TRACER_SCIENTIFIC_SIGNATURE_VERSION,
            name=self.__name,
            unit=self.__unit,
            recharge_mode=recharge_mode,
            recharge_constant_hex=recharge_constant,
            production_rate_hex=production_rate,
            decay_rate_hex=decay_rate,
            datemin_hex=_finite_float_hex(
                self.datemin,
                context=f"minimum date for tracer {self.__name}",
            ),
            datemax_hex=_finite_float_hex(
                self.datemax,
                context=f"maximum date for tracer {self.__name}",
            ),
            chronicle_size=chronicle_size,
            chronicle_dates_sha256=chronicle_dates_sha256,
            chronicle_values_sha256=chronicle_values_sha256,
            chronicle_sampling=self.__chronicle_sampling,
            outside_oldest=self.__outside_oldest,
        )

    def __check_date_range(self, date: float | npt.NDArray[np.float64]) -> bool:
        """Check whether every recharge date is covered by the tracer data.

        Parameters
        ----------
        date : float or ndarray
            One recharge date or several recharge dates.

        Returns
        -------
        bool
            ``True`` only if all dates lie between ``datemin`` and ``datemax``.
        """
        dates = np.asarray(date, dtype=float)
        return bool(np.all((dates >= self.datemin) & (dates <= self.datemax)))

    def __sample_chronicle(
        self,
        dates: npt.NDArray[np.float64],
        history_dates: npt.NDArray[np.float64],
        history_values: npt.NDArray[np.float64],
    ) -> npt.NDArray[np.float64]:
        """Sample in-range dates with the selected interpolation convention."""
        if self.__chronicle_sampling == "linear":
            if self.__recharge_chronicle_interp is None:
                raise _tracer_errors.TracerDataError(
                    f"Tracer {self.__name} has no recharge interpolator"
                )
            return np.asarray(self.__recharge_chronicle_interp(dates), dtype=float)
        indices = np.searchsorted(history_dates, dates, side="right") - 1
        indices = np.clip(indices, 0, len(history_values) - 1)
        return np.asarray(history_values[indices], dtype=float)

    def __recharge_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> npt.NDArray[np.float64]:
        """Return the concentration that entered the water at recharge.

        A chronicle follows the explicitly selected sampling policy. ``linear``
        interpolates between knots, whereas ``left_cell`` keeps the value at a
        knot constant until the next knot. Dates newer than the final knot
        contribute zero. Dates older than the first knot contribute either zero
        or the oldest value according to ``outside_oldest``.

        ``time`` is used only to create an output of the appropriate shape for
        constant or absent recharge.
        """
        if self.__has_chronicle:
            chronicle_interp = self.__recharge_chronicle_interp
            if chronicle_interp is None:
                raise _tracer_errors.TracerDataError(
                    f"Tracer {self.__name} has no recharge interpolator"
                )
            dates = np.asarray(date, dtype=float)
            chronicle = self.__recharge_chronicle_file
            if chronicle is None:
                raise _tracer_errors.TracerDataError(
                    f"Tracer {self.__name} has no recharge chronicle"
                )
            history_dates = chronicle.iloc[:, 0].to_numpy(dtype=float)
            history_values = chronicle.iloc[:, 1].to_numpy(dtype=float)

            if self.__check_date_range(dates):
                return self.__sample_chronicle(
                    dates,
                    history_dates,
                    history_values,
                )
            valid_mask = (dates >= self.datemin) & (dates <= self.datemax)
            if dates.ndim == 0:
                if dates < self.datemin and self.extends_oldest:
                    return np.asarray(history_values[0], dtype=float)
                return np.asarray(0.0, dtype=float)
            result = np.zeros_like(dates, dtype=float)
            if valid_mask.any():
                result[valid_mask] = self.__sample_chronicle(
                    dates[valid_mask],
                    history_dates,
                    history_values,
                )
            if self.extends_oldest:
                oldest_mask = dates < self.datemin
                result[oldest_mask] = history_values[0]
            return result
        if self.__has_constant_recharge:
            return self.__recharge_constant * np.ones_like(time, dtype=float)
        return np.zeros_like(time, dtype=float)

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """Calculate the concentration after underground travel.

        The result is the sum of two possible parts::

            surviving recharge input + production during travel

        If decay is enabled, it reduces the recharge input. It also reduces
        material produced early in the journey, so the production term tends
        towards an equilibrium rather than growing indefinitely.

        Parameters
        ----------
        date : float or ndarray
            Date on which the water entered the ground. For a sample collected
            in 2010 with an age of 20 years, pass ``date=1990``. During a full
            convolution, this is calculated as ``sampling_date - water_age``.
        time : float or ndarray
            Elapsed underground travel time, also called water age, in the same
            time unit used for the decay and production rates. The pair
            ``date=-inf, time=+inf`` is accepted as the mathematical limit used
            by some numerical integrations; other infinite inputs are rejected.

        Returns
        -------
        float or ndarray
            Final concentration. Scalar inputs give a ``float``; arrays allow
            many recharge dates and ages to be evaluated together.
        """
        try:
            date_array, time_array = np.broadcast_arrays(
                np.asarray(date, dtype=float),
                np.asarray(time, dtype=float),
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("Recharge dates and travel times must be numeric") from exc
        if np.any(np.isnan(date_array)):
            raise ValueError("Recharge dates must not be NaN")
        if np.any(np.isnan(time_array)) or np.any(time_array < 0.0):
            raise ValueError("Travel times must not be NaN and must be non-negative")

        # Probability-space quadrature can evaluate its upper endpoint, whose
        # water age is +infinity and recharge date is -infinity. This paired
        # value has a clear limiting meaning. A lone infinity does not describe
        # a physically or mathematically consistent recharge history.
        asymptotic_limit = np.isneginf(date_array) & np.isposinf(time_array)
        invalid_infinity = (
            np.isposinf(date_array)
            | np.isneginf(time_array)
            | (np.isneginf(date_array) & ~asymptotic_limit)
            | (np.isposinf(time_array) & ~asymptotic_limit)
        )
        if np.any(invalid_infinity):
            raise ValueError("Infinite inputs are allowed only as date=-inf, time=+inf")

        c = np.zeros_like(time_array, dtype=float)

        # Start with what entered the groundwater. Radioactive decay leaves only
        # a fraction exp(-rate * age) after the journey.
        if self.__has_chronicle or self.__has_constant_recharge:
            c1 = self.__recharge_concentration(date_array, time_array)

            if self.__decay_enabled:
                c1 = c1 * np.exp(-self.__decay_rate * time_array)

            c = c + c1

        # Geoproduction means creation of tracer underground. Without decay it
        # grows as rate * age. With decay, newly produced material accumulates
        # while older produced material simultaneously disappears.
        if self.__geoproduction_enabled:
            if self.__decay_enabled:
                c2 = (
                    self.__geoproduction_rate
                    * (1 - np.exp(-self.__decay_rate * time_array))
                    / self.__decay_rate
                )
            else:
                c2 = self.__geoproduction_rate * time_array
            c = c + c2

        result = np.asarray(c, dtype=float)
        return float(result) if result.ndim == 0 else result

    def mean_value(self, date: float) -> float:
        """Return the common uniform response scale for ``date``.

        This historical method name is retained for callers. Every tracer class
        now delegates to :func:`uniform_response_scale`, so the value has one
        meaning everywhere. It is a diagnostic used to replace a missing
        observation error, not an LPM-weighted concentration.

        Parameters
        ----------
        date : float
            Sampling date used to derive the range of possible water ages.

        Returns
        -------
        float
            Mean response magnitude over uniformly sampled recharge dates.
        """
        return uniform_response_scale(self, date)

    def max_value(self) -> float:
        """Return the largest measured recharge concentration in the CSV.

        This method examines the input chronicle only. It does not search the
        final response after decay or underground production, so it is intended
        mainly for plot scaling and inspection of chronicle-based tracers.

        Returns
        -------
        float
            Largest value in the chronicle's concentration column.

        Raises
        ------
        ValueError
            If the tracer uses a constant recharge or no recharge chronicle.
        """
        if not self.__has_chronicle:
            raise ValueError(
                f"Tracer {self.__name} has no recharge chronicle. "
                "max_value() only works with chronicle-based tracers."
            )
        chronicle = self.__recharge_chronicle_file
        if chronicle is None:
            raise _tracer_errors.TracerDataError(
                f"Tracer {self.__name} has no loaded recharge data"
            )
        return float(chronicle.iloc[:, 1].max())

    @property
    def convolution_dates(self) -> npt.NDArray[np.float64] | None:
        """Return measured recharge dates that help place calculation intervals.

        The convolution keeps these dates as interval boundaries so it does not
        unnecessarily smooth over changes already identified in the input data.
        ``None`` means there is no measured chronicle to guide those boundaries.
        """
        if self.__recharge_chronicle_file is None:
            return None
        dates = self.__recharge_chronicle_file.iloc[:, 0].to_numpy(
            dtype=float,
            copy=True,
        )
        dates.setflags(write=False)
        return dates

    @property
    def convolution_initial_bins(self) -> int:
        """Return the starting 64 age intervals used without a chronicle."""
        return 64

    def display(self, display_options: DisplayOptions) -> None:
        """Print the tracer name and/or create diagnostic figures.

        When a recharge chronicle exists, the first figure shows the measured
        input through calendar time. The second figure follows water recharged
        between ``datemin`` and ``datemax`` and asks what remains at
        ``datemax`` after the corresponding travel time.

        Parameters
        ----------
        display_options : DisplayOptions
            Selects text output, figure creation, destination and figure closing.
        """
        if display_options.text:
            print("chemical:", self.__name)

        if not display_options.figure:
            return

        # First show the concentrations that originally entered the groundwater.
        if self.__has_chronicle:
            chronicle = self.__recharge_chronicle_file
            if chronicle is None:
                raise _tracer_errors.TracerDataError(
                    f"Tracer {self.__name} has no loaded recharge data"
                )
            recharge_figure, recharge_axis = plt.subplots(figsize=(6, 4))
            chronicle.plot(
                x=chronicle.columns[0],
                y=chronicle.columns[1],
                title="input chronicle (recharge) for " + self.__name,
                ax=recharge_axis,
            )
            finalize_figure(
                recharge_figure,
                display_options.figure_path(self.__name + "_recharge"),
                close=display_options.figure_close,
            )

        # Next evaluate every recharge date as water observed on ``datemax``.
        # Earlier recharge dates correspond to older water.
        date = np.linspace(self.datemin, self.datemax, 1000)
        time = self.datemax - date
        c = self.get_concentration(date, time)

        figure, axis = create_figure(
            x_label="date",
            y_label="concentrations",
            title=self.__name,
        )

        axis.plot(date, c, "r", label=self.__name)

        finalize_figure(
            figure,
            display_options.figure_path(self.__name + "_chronicle"),
            close=display_options.figure_close,
        )


__all__ = [
    "TRACER_SCIENTIFIC_SIGNATURE_VERSION",
    "Tracer",
    "TracerScientificSignature",
]
