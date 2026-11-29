# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file loads tracer metadata and recharge histories, validates and
# interpolates concentrations, and exposes the response used by convolution.
# It combines recharge concentration with optional decay and production, while
# a scientific signature records the effective values used by a reproducible run.

"""Core tracer data model and I/O utilities.

Loads tracer recharge chronologies from local datasets, provides
interpolation and accessors for concentration values, and exposes
helper methods used by convolution and calibration modules. This
module is the entry point for tracer-specific metadata and data
normalization.
"""

from __future__ import annotations

import hashlib
import json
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
from pyages.tracer.config import load_tracer_config

if TYPE_CHECKING:
    from pyages.tracer.extensions import TracerProvenance

TRACER_SCIENTIFIC_SIGNATURE_VERSION = 1


def _finite_float_hex(value: object, *, context: str) -> str:
    """Return one finite effective tracer value without decimal rounding."""
    try:
        numeric = float(cast(Any, value))
    except (TypeError, ValueError) as exc:
        raise _tracer_errors.TracerDataError(f"{context} must be numeric") from exc
    if not np.isfinite(numeric):
        raise _tracer_errors.TracerDataError(f"{context} must be finite")
    return numeric.hex()


def _scientific_array_digest(values: np.ndarray) -> tuple[int, str]:
    """Hash a finite vector in canonical little-endian float64 form."""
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
    """Versioned identity of the effective tracer response loaded in memory.

    Source paths, comments, and formatting are excluded. Chronicle digests cover
    the two numeric vectors supplied to interpolation; scalar configuration
    covers the constant-recharge, decay, and production branches.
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

    @property
    def sha256(self) -> str:
        """Return a canonical digest of all effective tracer inputs."""
        serialized = json.dumps(
            asdict(self),
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return hashlib.sha256(serialized).hexdigest()


class Tracer:
    """
    Chemical tracer for groundwater age dating.

    Represents a chemical element (atom, isotope, or molecule) used as a tracer
    in hydrogeological studies. Manages atmospheric recharge chronicles,
    radioactive decay, and geoproduction for groundwater age dating applications.

    Attributes
    ----------
    name : str
        Tracer identifier (e.g., 'cfc11', 'kr85', '3H')
    unit : str
        Concentration units (e.g., 'pptv', 'TU', 'pmC')
    datemin : float
        Minimum valid date for concentration computation
    datemax : float
        Maximum valid date for concentration computation

    Examples
    --------
        >>> from pathlib import Path
        >>> tracer_dir = Path("data_core/data_tracer")
        >>> tracer = Tracer(tracer_dir, name="cfc11")
        >>> print(tracer.name, tracer.unit)
        cfc11 pptv
        >>> concentration = tracer.get_concentration(date=2010.0, time=20.0)

    Notes
    -----
        Configuration is loaded from YAML format: {data_tracer}/{name}/{name}.yaml
        Optional recharge chronicle from {data_tracer}/{name}/recharge.csv

    """

    def __init__(self, dir_tracer: Path | str, name: str = "") -> None:
        """
        Tracer Class Constructor from an ensemble of external files.

        Parameters
        ----------
        dir_tracer : Path or str
            Root directory where the tracers are stored.
            High-level callers normally use
            `pyages.config.paths.DIRECTORY_TRACER_DATA`.
        name : str
            Tracer name (e.g., 'cfc11', 'kr85', '3H')

        Raises
        ------
        _tracer_errors.TracerDataError
            If configuration files cannot be read
        _tracer_errors.TracerConfigError
            If configuration is invalid or incomplete
        """
        root = Path(dir_tracer)
        config = load_tracer_config(root / name / f"{name}.yaml", name)

        self._data_directory = root
        self._provenance: TracerProvenance | None = None
        self.__name = name
        self.__unit = config.unit
        self.__recharge_constant = config.recharge_constant or 0.0
        self.__has_constant_recharge = config.recharge_constant is not None
        self.__has_chronicle = config.has_chronicle
        self.__geoproduction_enabled = config.production_rate is not None
        self.__geoproduction_rate = config.production_rate or 0.0
        self.__decay_enabled = config.decay_rate is not None
        self.__decay_rate = config.decay_rate or 0.0
        datemin = config.datemin
        datemax = config.datemax
        self.__recharge_chronicle_file: pd.DataFrame | None = None
        self.__recharge_chronicle_interp: interpolate.interp1d | None = None

        # Load recharge chronicle if specified
        if self.__has_chronicle:
            recharge_file = root / name / "recharge.csv"
            try:
                # Read CSV, skipping comment lines starting with #
                self.__recharge_chronicle_file = pd.read_csv(recharge_file, comment="#")
            except FileNotFoundError as exc:
                raise _tracer_errors.TracerDataError(
                    f"Recharge chronicle CSV file not found: {recharge_file}\n"
                    f"Please create a recharge.csv file for tracer '{name}'"
                ) from exc
            except (OSError, UnicodeError, pd.errors.ParserError) as e:
                raise _tracer_errors.TracerDataError(
                    f"Error reading recharge chronicle {recharge_file}: {e}"
                ) from e

            # Create interpolation function for the input chronicle
            self.__recharge_chronicle_interp = interpolate.interp1d(
                self.__recharge_chronicle_file.iloc[:, 0],
                self.__recharge_chronicle_file.iloc[:, 1],
                kind="linear",
            )

            # Update date range from chronicle
            datemin = float(self.__recharge_chronicle_file.iloc[:, 0].min())
            datemax = float(self.__recharge_chronicle_file.iloc[:, 0].max())

        # Validate that required data are provided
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
        # Construction establishes a complete public interval. Keeping these
        # attributes non-optional documents that lifecycle guarantee.
        self.datemin = float(datemin)
        self.datemax = float(datemax)

    @property
    def unit(self) -> str:
        """Unit of tracer concentration (e.g., 'pptv', 'TU', 'pmC')."""
        return self.__unit

    @property
    def name(self) -> str:
        """Tracer name (e.g., 'cfc11', 'kr85', '3H')."""
        return self.__name

    @property
    def tracer_data_directory(self) -> Path:
        """Return the effective root containing this tracer's data folder."""
        return self._data_directory

    @property
    def provenance(self) -> TracerProvenance | None:
        """Return factory-attached construction provenance when available."""
        return self._provenance

    def _attach_provenance(self, provenance: TracerProvenance) -> None:
        """Attach factory-resolved provenance exactly once."""
        if self._provenance is not None and self._provenance != provenance:
            raise RuntimeError("Tracer provenance is already attached")
        self._provenance = provenance

    def scientific_signature(self) -> TracerScientificSignature:
        """Return immutable provenance for the effective response calculation.

        The signature is derived from normalized values already loaded by this
        instance, never from source paths or a later reread of input files.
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
        )

    def __check_date_range(self, date: float | npt.NDArray[np.float64]) -> bool:
        """
        Checks that date is in admissible range, whether it is a scalar or an array.

        Parameters
        ----------
        date : float or ndarray
            Single date or array of dates to check

        Returns
        -------
        bool
            True if all dates are within [datemin, datemax], False otherwise
        """
        if isinstance(date, np.ndarray):
            return not (any(date > self.datemax) or any(date < self.datemin))
        else:
            return (date <= self.datemax) and (date >= self.datemin)

    def __recharge_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> npt.NDArray[np.float64]:
        """Return recharge input, using zero outside a chronicle's date range."""
        if self.__has_chronicle:
            chronicle_interp = self.__recharge_chronicle_interp
            if chronicle_interp is None:
                raise _tracer_errors.TracerDataError(
                    f"Tracer {self.__name} has no recharge interpolator"
                )
            if self.__check_date_range(date):
                return np.asarray(chronicle_interp(date), dtype=float)
            if isinstance(date, np.ndarray):
                valid_mask = (date >= self.datemin) & (date <= self.datemax)
                result = np.zeros_like(date, dtype=float)
                if valid_mask.any():
                    result[valid_mask] = chronicle_interp(date[valid_mask])
                return result
            return np.asarray(0.0, dtype=float)
        if self.__has_constant_recharge:
            return self.__recharge_constant * np.ones_like(time, dtype=float)
        return np.zeros_like(time, dtype=float)

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """
        Computes concentrations of tracers.

        Parameters
        ----------
        date : float or ndarray
            Date(s) at which concentrations are computed.
            date - time = date of recharge for the input chronicle
        time : float or ndarray
            Time(s) at which concentrations are computed.
            Time necessary for decay and geoproduction

        Returns
        -------
        float or ndarray
            Concentrations at the given date and time. Returns float if inputs
            are scalars, ndarray if inputs are arrays.
        """
        c = np.zeros_like(time, dtype=float)

        # Compute recharge component
        if self.__has_chronicle or self.__has_constant_recharge:
            c1 = self.__recharge_concentration(date, time)

            # Apply decay to recharge component
            if self.__decay_enabled:
                c1 = c1 * np.exp(-self.__decay_rate * time)

            c = c + c1

        # Compute geoproduction component
        if self.__geoproduction_enabled:
            if self.__decay_enabled:
                c2 = (
                    self.__geoproduction_rate
                    * (1 - np.exp(-self.__decay_rate * time))
                    / self.__decay_rate
                )
            else:
                c2 = self.__geoproduction_rate * time
            c = c + c2

        result = np.asarray(c, dtype=float)
        return float(result) if result.ndim == 0 else result

    def mean_value(self, date: float) -> float:
        """
        Mean value of chronicle taken at date "date".

        Parameters
        ----------
        date : float
            Reference date for computing the mean

        Returns
        -------
        float
            Mean concentration value over the chronicle period
        """
        # Sampling dates
        t = self.datemin + (date - self.datemin) * np.arange(0, 1, 1 / 1000)
        # Computes convolution
        return float(np.mean(self.get_concentration(t, date - t)))

    def max_value(self) -> float:
        """
        Max value of recharge chronicle concentrations.

        Returns
        -------
        float
            Maximum concentration value

        Raises
        ------
        ValueError
            If tracer has no recharge chronicle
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
        """Return recharge chronicle dates used as convolution grid knots."""
        if self.__recharge_chronicle_file is None:
            return None
        return self.__recharge_chronicle_file.iloc[:, 0].to_numpy(dtype=float)

    @property
    def convolution_initial_bins(self) -> int:
        """Return the initial grid size used when no chronicle is available."""
        return 64

    def display(self, display_options: DisplayOptions) -> None:
        """
        Display chemical element with plots.

        Parameters
        ----------
        display_options : DisplayOptions
            Display configuration options
        """
        if display_options.text:
            print("chemical:", self.__name)

        if not display_options.figure:
            return

        # Plotting the input chronicle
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

        # extracting the data
        date = np.linspace(self.datemin, self.datemax, 1000)
        time = self.datemax - date
        c = self.get_concentration(date, time)

        figure, axis = create_figure(
            x_label="date",
            y_label="concentrations",
            title=self.__name,
        )

        # plot of the data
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
