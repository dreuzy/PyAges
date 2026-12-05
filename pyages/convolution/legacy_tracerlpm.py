# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Historical TracerLPM dispersion-model convolution conventions.

This module intentionally does not replace PyAges's continuous convolution.
It provides an explicit compatibility backend for reproducing the numerical
loop distributed with TracerLPM 1.1.  The historical loop uses a model-specific
age grid, floors the sampling date onto that grid, evaluates the tracer at bin
midpoints, and stops after the mean age when new increments become negligible.

The caller remains responsible for constructing chronicle tracers with
``sampling="left_cell"`` and ``outside_oldest="extend_oldest"`` when exact
TracerLPM history semantics are required.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass
from typing import TypeAlias, cast

import numpy as np
import numpy.typing as npt

from pyages.convolution.errors import ConvolutionError
from pyages.lpm.models.inverse_gaussian import InverseGaussianLpm
from pyages.tracer.protocols import ConvolutionTracerProtocol

_MAX_TRUSTED_QUANTILE_BINS = 5_000_000
_DM_CHUNK_BINS = 65_536
_MAX_CACHED_DM_RESPONSE_VALUES = 2_000_000
_TAIL_NODES, _TAIL_WEIGHTS = np.polynomial.legendre.leggauss(128)
_TAIL_NODES.setflags(write=False)
_TAIL_WEIGHTS.setflags(write=False)

FloatArray: TypeAlias = npt.NDArray[np.float64]


@dataclass(frozen=True)
class LegacyTracerLpmDmResult:
    """Result and numerical trace of one historical DM evaluation."""

    concentration: float
    internal_step_years: float
    used_internal_bins: int
    represented_mass: float

    @property
    def diagnostic_bins(self) -> int:
        """Return the historical bins represented in convolution diagnostics."""
        return self.used_internal_bins


@dataclass(frozen=True)
class LegacyTracerLpmCellResult:
    """Result and numerical trace of constant-cell history integration."""

    concentration: float
    used_history_cells: int
    used_subcells: int
    represented_mass: float

    @property
    def diagnostic_bins(self) -> int:
        """Return the history subcells represented in convolution diagnostics."""
        return self.used_subcells


LegacyTracerLpmResult: TypeAlias = LegacyTracerLpmDmResult | LegacyTracerLpmCellResult


@dataclass(frozen=True)
class _DmConfiguration:
    """Validated parameter-dependent state for one historical DM proposal."""

    component: InverseGaussianLpm
    mean_age: float
    step: float
    end_date: float
    n_bins: int


@dataclass(frozen=True)
class _PreparedDmResponse:
    """Immutable tracer responses for consecutive historical DM bin indices."""

    last_index: int
    values: FloatArray


@dataclass(frozen=True)
class _PreparedHistoryCells:
    """Parameter-independent geometry and tracer response for history cells."""

    sub_low: FloatArray
    sub_high: FloatArray
    response: FloatArray
    used_cells: int

    @property
    def used_subcells(self) -> int:
        """Return the number of prepared tracer-response subcells."""
        return int(self.response.size)


def _inverse_gaussian(lpm: object) -> InverseGaussianLpm:
    """Return a native inverse-Gaussian component from a wrapper or model."""
    if isinstance(lpm, InverseGaussianLpm):
        return lpm
    delegate = getattr(lpm, "_delegate", None)
    if callable(delegate):
        candidate = delegate()
        if isinstance(candidate, InverseGaussianLpm):
            return candidate
    raise ConvolutionError(
        "legacy_tracerlpm_dm requires an inverse-Gaussian dispersion model"
    )


def is_legacy_tracerlpm_dm_compatible(lpm: object) -> bool:
    """Whether ``lpm`` exposes the inverse-Gaussian DM used by TracerLPM."""
    try:
        _inverse_gaussian(lpm)
    except ConvolutionError:
        return False
    return True


def _history_step(tracer: ConvolutionTracerProtocol) -> float:
    dates = tracer.convolution_dates
    if dates is None:
        raise ConvolutionError(
            "legacy_tracerlpm_dm with mean age >= 100 years requires dated "
            "recharge history knots"
        )
    differences = np.diff(np.asarray(dates, dtype=float))
    positive = differences[np.isfinite(differences) & (differences > 0.0)]
    if positive.size == 0:
        raise ConvolutionError(
            "legacy_tracerlpm_dm requires increasing recharge history dates"
        )
    return float(np.min(positive))


def _maximum_legacy_age(
    component: InverseGaussianLpm,
    mean_age: float,
    sigma: float,
    step: float,
    tail_probability: float,
) -> float:
    """Return a stable finite horizon for the vectorized historical loop."""
    if sigma / mean_age < 0.01:
        # The inverse-CDF implementation becomes both slow and inaccurate in
        # this nearly deterministic regime.  TracerLPM's increment-based
        # stopping test lies well inside this conservative normal-limit span.
        upper_quantile = mean_age + 20.0 * sigma
    else:
        upper_quantile = float(
            np.asarray(
                component.cdf_inv(1.0 - tail_probability),
                dtype=float,
            ).item()
        )
        if not math.isfinite(upper_quantile):
            upper_quantile = mean_age + 20.0 * sigma
    maximum_age = max(mean_age + 20.0 * step, upper_quantile)
    n_bins = max(2, int(math.ceil(maximum_age / step)))
    if n_bins <= _MAX_TRUSTED_QUANTILE_BINS:
        return maximum_age

    # ``InverseGaussianLpm.cdf_inv`` can also lose accuracy close to the
    # deterministic limit without crossing the ratio guard above.  The
    # historical VBA loop never allocates a quantile-sized grid: it stops once
    # post-mean increments are negligible.
    return mean_age + max(20.0 * step, 20.0 * sigma)


def _dm_configuration(
    tracer: ConvolutionTracerProtocol,
    sample_date: float,
    lpm: object,
    tail_probability: float,
    *,
    history_step: float | None = None,
) -> _DmConfiguration:
    """Validate one DM proposal and derive its historical grid controls."""
    component = _inverse_gaussian(lpm)
    try:
        mean_age = float(component.p["mu"])
        sigma = float(component.p["sigma"])
        date = float(sample_date)
    except (KeyError, TypeError, ValueError) as exc:
        raise ConvolutionError(
            "legacy_tracerlpm_dm requires finite numeric mu, sigma, and date"
        ) from exc
    if (
        not np.isfinite(mean_age)
        or not np.isfinite(sigma)
        or not np.isfinite(date)
        or mean_age <= 0.0
        or sigma <= 0.0
    ):
        raise ConvolutionError(
            "legacy_tracerlpm_dm requires finite positive mu and sigma and a "
            "finite sample date"
        )
    if not 0.0 < tail_probability < 1.0:
        raise ConvolutionError("tail_probability must lie strictly between 0 and 1")

    dispersion_parameter = 0.5 * (sigma / mean_age) ** 2
    step = 1.0 / 12.0 if dispersion_parameter < 1.0 else 1.0 / 24.0
    if mean_age >= 100.0:
        step = history_step if history_step is not None else _history_step(tracer)

    year = math.floor(date)
    fraction = date - year
    end_date = year + math.floor(fraction / step + 1.0e-12) * step
    if math.isclose(end_date, date, rel_tol=0.0, abs_tol=1.0e-12):
        # This fixed one-month retreat is present in DM_VB even when the
        # internal step is half a month.
        end_date -= 1.0 / 12.0

    maximum_age = _maximum_legacy_age(
        component,
        mean_age,
        sigma,
        step,
        tail_probability,
    )
    n_bins = max(2, int(math.ceil(maximum_age / step)))
    if n_bins > _MAX_TRUSTED_QUANTILE_BINS:
        raise ConvolutionError(
            "legacy_tracerlpm_dm trial requires an unsafe internal grid "
            f"({n_bins} bins at step {step:g} years); reject this numerical "
            "proposal instead of allocating the grid"
        )
    return _DmConfiguration(
        component=component,
        mean_age=mean_age,
        step=step,
        end_date=end_date,
        n_bins=n_bins,
    )


def _validated_dm_response(
    tracer: ConvolutionTracerProtocol,
    end_date: float,
    step: float,
    first_index: int,
    last_index: int,
) -> FloatArray:
    """Evaluate one consecutive response slice on the historical DM grid."""
    indices = np.arange(first_index, last_index + 1, dtype=float)
    high = indices * step
    midpoint_age = high - 0.5 * step
    recharge_dates = end_date - high
    response = np.asarray(
        tracer.get_concentration(recharge_dates, midpoint_age),
        dtype=float,
    )
    expected_shape = (last_index - first_index + 1,)
    try:
        response = np.asarray(np.broadcast_to(response, expected_shape), dtype=float)
    except ValueError as exc:
        raise ConvolutionError(
            "tracer response cannot be matched to the historical DM grid"
        ) from exc
    if not np.all(np.isfinite(response)):
        raise ConvolutionError(
            "tracer returned non-finite values on the historical DM grid"
        )
    return response


def _convolve_dm_chunks(
    configuration: _DmConfiguration,
    response_slice: object,
) -> LegacyTracerLpmDmResult:
    """Evaluate only the prefix needed by TracerLPM's first stopping event."""
    if not callable(response_slice):  # pragma: no cover - internal contract
        raise TypeError("response_slice must be callable")
    component = configuration.component
    step = configuration.step
    mean_age = configuration.mean_age
    cumulative_value = 0.0
    used_bins = 0
    concentration = 0.0
    mass_prefix: list[FloatArray] = []

    for first_index in range(2, configuration.n_bins + 1, _DM_CHUNK_BINS):
        last_index = min(
            first_index + _DM_CHUNK_BINS - 1,
            configuration.n_bins,
        )
        high_indices = np.arange(first_index, last_index + 1, dtype=float)
        high = high_indices * step
        low = high - step
        # Keep the two historical CDF calls: evaluating one joined edge array
        # changes final rounding by a few ulps on some SciPy versions.
        mass = np.asarray(component.cdf(high), dtype=float) - np.asarray(
            component.cdf(low), dtype=float
        )
        mass = np.maximum(mass, 0.0)
        response = np.asarray(response_slice(first_index, last_index), dtype=float)
        if response.shape != mass.shape:
            raise ConvolutionError(
                "tracer response cannot be matched to the historical DM grid"
            )
        increments = response * mass
        if used_bins:
            # Including the preceding cumulative value makes NumPy perform the
            # same sequential recurrence as one full-array ``np.cumsum``.
            with_carry = np.concatenate(
                (np.asarray([cumulative_value], dtype=float), increments)
            )
            cumulative = np.cumsum(with_carry)[1:]
        else:
            cumulative = np.cumsum(increments)
        nonzero = cumulative != 0.0
        stopping = np.flatnonzero(
            (high > mean_age)
            & nonzero
            & ((increments / np.where(nonzero, cumulative, 1.0)) * 10.0 < 1.0e-6)
        )
        if stopping.size:
            local_last = int(stopping[0])
            mass_prefix.append(mass[: local_last + 1])
            used_bins += local_last + 1
            concentration = float(cumulative[local_last])
            break
        mass_prefix.append(mass)
        used_bins += int(mass.size)
        cumulative_value = float(cumulative[-1])
        concentration = cumulative_value

    if not math.isfinite(concentration):
        raise ConvolutionError(
            "legacy_tracerlpm_dm produced a non-finite concentration"
        )
    represented_mass = float(np.sum(np.concatenate(mass_prefix)))
    return LegacyTracerLpmDmResult(
        concentration=concentration,
        internal_step_years=step,
        used_internal_bins=used_bins,
        represented_mass=represented_mass,
    )


def convolve_legacy_tracerlpm_dm(
    tracer: ConvolutionTracerProtocol,
    sample_date: float,
    lpm: object,
    *,
    tail_probability: float = 1.0e-12,
) -> LegacyTracerLpmDmResult:  # noqa: C901
    """Evaluate one tracer with TracerLPM 1.1's historical DM loop.

    The implementation is a static reimplementation of the documented VBA
    conventions.  It does not execute the historical workbook or XLL.
    """
    configuration = _dm_configuration(
        tracer,
        sample_date,
        lpm,
        tail_probability,
    )
    return _convolve_dm_chunks(
        configuration,
        lambda first, last: _validated_dm_response(
            tracer,
            configuration.end_date,
            configuration.step,
            first,
            last,
        ),
    )


def _validated_history_dates(
    tracer: ConvolutionTracerProtocol,
) -> np.ndarray:
    raw_dates = tracer.convolution_dates
    if raw_dates is None:
        raise ConvolutionError(
            "legacy history-cell integration requires dated recharge history knots"
        )
    dates = np.asarray(raw_dates, dtype=float)
    if (
        dates.ndim != 1
        or dates.size < 2
        or not np.all(np.isfinite(dates))
        or not np.all(np.diff(dates) > 0.0)
    ):
        raise ConvolutionError(
            "legacy history-cell integration requires increasing finite history dates"
        )
    return dates


def _prepare_finite_history_cells(
    tracer: ConvolutionTracerProtocol,
    date: float,
    dates: np.ndarray,
    subdivisions: int,
) -> _PreparedHistoryCells:
    """Prepare history-cell geometry and tracer values independently of an LPM."""
    left_dates = dates[:-1]
    right_dates = np.minimum(dates[1:], date)
    valid = (left_dates < date) & (right_dates > left_dates)
    left_dates = left_dates[valid]
    right_dates = right_dates[valid]
    used_cells = int(left_dates.size)
    if not used_cells:
        empty = np.asarray([], dtype=float).reshape(0, subdivisions)
        empty.setflags(write=False)
        return _PreparedHistoryCells(empty, empty, empty, 0)
    age_low = date - right_dates
    age_high = date - left_dates
    fractions = np.arange(subdivisions + 1, dtype=float) / subdivisions
    widths = age_high - age_low
    edges = age_low[:, None] + widths[:, None] * fractions[None, :]
    sub_low = edges[:, :-1]
    sub_high = edges[:, 1:]
    midpoint = 0.5 * (sub_low + sub_high)
    response = np.asarray(
        tracer.get_concentration(date - midpoint, midpoint),
        dtype=float,
    )
    if response.shape != sub_low.shape or not np.all(np.isfinite(response)):
        raise ConvolutionError("tracer response is invalid on historical history cells")
    sub_low.setflags(write=False)
    sub_high.setflags(write=False)
    response.setflags(write=False)
    return _PreparedHistoryCells(sub_low, sub_high, response, used_cells)


def _integrate_finite_history_cells(
    prepared: _PreparedHistoryCells,
    cdf: object,
) -> tuple[float, float, int, int]:
    if not callable(cdf):  # pragma: no cover - guarded by public boundary
        raise ConvolutionError("legacy history-cell integration requires an LPM CDF")
    if not prepared.used_cells:
        return 0.0, 0.0, 0, 0
    mass = np.asarray(cdf(prepared.sub_high), dtype=float) - np.asarray(
        cdf(prepared.sub_low), dtype=float
    )
    mass = np.maximum(mass, 0.0)
    return (
        float(np.sum(prepared.response * mass)),
        float(np.sum(mass)),
        prepared.used_cells,
        int(mass.size),
    )


def _integrate_extended_oldest_tail(
    tracer: ConvolutionTracerProtocol,
    date: float,
    oldest_date: float,
    cdf: object,
    inverse: object,
    tail_probability: float,
) -> tuple[float, float, int]:
    if not bool(getattr(tracer, "extends_oldest", False)):
        return 0.0, 0.0, 0
    if not callable(cdf) or not callable(inverse):
        raise ConvolutionError("oldest-value extension requires an LPM inverse CDF")
    tail_start = max(date - oldest_date, 0.0)
    p0 = min(max(float(np.asarray(cdf(tail_start))), 0.0), 1.0)
    pmax = 1.0 - tail_probability
    if p0 >= pmax:
        return 0.0, 0.0, 0
    probabilities = p0 + 0.5 * (_TAIL_NODES + 1.0) * (pmax - p0)
    ages = np.asarray(inverse(probabilities), dtype=float)
    response = np.asarray(
        tracer.get_concentration(date - ages, ages),
        dtype=float,
    )
    if response.shape != ages.shape or not np.all(np.isfinite(response)):
        raise ConvolutionError("tracer response is invalid in the extended oldest tail")
    return (
        0.5 * (pmax - p0) * float(np.dot(_TAIL_WEIGHTS, response)),
        pmax - p0,
        len(ages),
    )


def _convolve_prepared_history_cells(
    tracer: ConvolutionTracerProtocol,
    date: float,
    oldest_date: float,
    lpm: object,
    prepared: _PreparedHistoryCells,
    tail_probability: float,
) -> LegacyTracerLpmCellResult:
    """Apply parameter-dependent probabilities to prepared history cells."""
    cdf = getattr(lpm, "cdf", None)
    inverse = getattr(lpm, "cdf_inv", None)
    if not callable(cdf):
        raise ConvolutionError("legacy history-cell integration requires an LPM CDF")
    concentration, represented_mass, used_cells, used_subcells = (
        _integrate_finite_history_cells(prepared, cdf)
    )
    tail_concentration, tail_mass, tail_subcells = _integrate_extended_oldest_tail(
        tracer,
        date,
        oldest_date,
        cdf,
        inverse,
        tail_probability,
    )
    concentration += tail_concentration
    represented_mass += tail_mass
    used_subcells += tail_subcells
    if not math.isfinite(concentration):
        raise ConvolutionError(
            "legacy history-cell integration produced a non-finite concentration"
        )
    return LegacyTracerLpmCellResult(
        concentration=concentration,
        used_history_cells=used_cells,
        used_subcells=used_subcells,
        represented_mass=represented_mass,
    )


class LegacyTracerLpmEvaluator:
    """Own all reusable state of the opt-in TracerLPM compatibility backend.

    The historical probabilities still change with every LPM proposal. Tracer
    responses, history-cell geometry, and quadrature nodes do not, so this
    evaluator prepares them once and keeps them outside PyAges's ordinary
    continuous-convolution engine.
    """

    def __init__(
        self,
        tracer: ConvolutionTracerProtocol,
        sample_date: float,
        *,
        tail_probability: float = 1.0e-12,
    ) -> None:
        """Create an empty compatibility cache for one tracer and sample date."""
        self._tracer = tracer
        self._sample_date = float(sample_date)
        self._tail_probability = float(tail_probability)
        self._dm_responses: dict[tuple[float, float], _PreparedDmResponse] = {}
        self._history_cells: dict[int, _PreparedHistoryCells] = {}
        self._history_step_years: float | None = None
        self._oldest_history_date: float | None = None

    def with_sample_date(self, sample_date: float) -> LegacyTracerLpmEvaluator:
        """Return an empty evaluator for another date, preserving isolation."""
        return LegacyTracerLpmEvaluator(
            self._tracer,
            sample_date,
            tail_probability=self._tail_probability,
        )

    def clone_prepared(self) -> LegacyTracerLpmEvaluator:
        """Clone mutable cache containers while sharing immutable arrays."""
        clone = LegacyTracerLpmEvaluator(
            self._tracer,
            self._sample_date,
            tail_probability=self._tail_probability,
        )
        clone._dm_responses = dict(self._dm_responses)
        clone._history_cells = dict(self._history_cells)
        clone._history_step_years = self._history_step_years
        clone._oldest_history_date = self._oldest_history_date
        return clone

    def _prepared_history_step(self) -> float:
        step = self._history_step_years
        if step is None:
            step = _history_step(self._tracer)
            self._history_step_years = step
        return step

    def _history_step_for(self, lpm: object) -> float | None:
        """Prepare the chronicle step only for the old-mean DM regime."""
        component = _inverse_gaussian(lpm)
        try:
            mean_age = float(component.p["mu"])
        except (KeyError, TypeError, ValueError):
            return None
        if math.isfinite(mean_age) and mean_age >= 100.0:
            return self._prepared_history_step()
        return None

    def _prepared_history_cells(self, subdivisions: int) -> _PreparedHistoryCells:
        prepared = self._history_cells.get(subdivisions)
        if prepared is None:
            dates = _validated_history_dates(self._tracer)
            self._oldest_history_date = float(dates[0])
            prepared = _prepare_finite_history_cells(
                self._tracer,
                self._sample_date,
                dates,
                subdivisions,
            )
            self._history_cells[subdivisions] = prepared
        return prepared

    def _ensure_dm_response(
        self,
        configuration: _DmConfiguration,
        last_index: int,
    ) -> _PreparedDmResponse | None:
        key = (configuration.step, configuration.end_date)
        prepared = self._dm_responses.get(key)
        other_values = sum(
            item.values.size
            for other_key, item in self._dm_responses.items()
            if other_key != key
        )
        available = max(_MAX_CACHED_DM_RESPONSE_VALUES - other_values, 0)
        target_count = min(last_index - 1, available)
        target_index = target_count + 1
        previous_index = prepared.last_index if prepared is not None else 1
        if target_index <= previous_index:
            return prepared
        addition = _validated_dm_response(
            self._tracer,
            configuration.end_date,
            configuration.step,
            previous_index + 1,
            target_index,
        )
        values = (
            addition
            if prepared is None
            else np.concatenate((prepared.values, addition))
        )
        values.setflags(write=False)
        prepared = _PreparedDmResponse(target_index, values)
        self._dm_responses[key] = prepared
        return prepared

    def _dm_response_slice(
        self,
        configuration: _DmConfiguration,
        first_index: int,
        last_index: int,
    ) -> FloatArray:
        prepared = self._ensure_dm_response(configuration, last_index)
        pieces: list[FloatArray] = []
        next_index = first_index
        if prepared is not None and first_index <= prepared.last_index:
            cached_last = min(last_index, prepared.last_index)
            pieces.append(prepared.values[first_index - 2 : cached_last - 1])
            next_index = cached_last + 1
        if next_index <= last_index:
            pieces.append(
                _validated_dm_response(
                    self._tracer,
                    configuration.end_date,
                    configuration.step,
                    next_index,
                    last_index,
                )
            )
        if len(pieces) == 1:
            return pieces[0]
        return np.concatenate(pieces)

    def prepare(self, lpm: object, *, subdivisions: int = 16) -> bool:
        """Prepare invariant state when this dated tracer supports legacy mode."""
        if self._tracer.convolution_dates is None:
            return False
        weighted_components = getattr(lpm, "weighted_components", None)
        if callable(weighted_components):
            components = cast(
                Iterable[tuple[object, object]],
                weighted_components(),
            )
            for _weight, component in components:
                self.prepare(component, subdivisions=subdivisions)
            return True
        if is_legacy_tracerlpm_dm_compatible(lpm):
            configuration = _dm_configuration(
                self._tracer,
                self._sample_date,
                lpm,
                self._tail_probability,
                history_step=self._history_step_for(lpm),
            )
            first_chunk_last = min(
                configuration.n_bins,
                _DM_CHUNK_BINS + 1,
            )
            self._ensure_dm_response(configuration, first_chunk_last)
        else:
            self._prepared_history_cells(subdivisions)
        return True

    def convolve(
        self,
        lpm: object,
        *,
        subdivisions: int = 16,
    ) -> LegacyTracerLpmResult | None:
        """Evaluate one proposal, reusing every parameter-independent array."""
        if self._tracer.convolution_dates is None:
            return None
        if is_legacy_tracerlpm_dm_compatible(lpm):
            configuration = _dm_configuration(
                self._tracer,
                self._sample_date,
                lpm,
                self._tail_probability,
                history_step=self._history_step_for(lpm),
            )
            return _convolve_dm_chunks(
                configuration,
                lambda first, last: self._dm_response_slice(
                    configuration,
                    first,
                    last,
                ),
            )
        if (
            isinstance(subdivisions, bool)
            or not isinstance(subdivisions, int)
            or subdivisions < 1
        ):
            raise ConvolutionError("subdivisions must be an integer >= 1")
        if not 0.0 < self._tail_probability < 1.0:
            raise ConvolutionError("tail_probability must lie strictly between 0 and 1")
        prepared_cells = self._prepared_history_cells(subdivisions)
        oldest_date = self._oldest_history_date
        if oldest_date is None:  # pragma: no cover - established by preparation
            raise ConvolutionError("legacy history-cell preparation is incomplete")
        return _convolve_prepared_history_cells(
            self._tracer,
            self._sample_date,
            oldest_date,
            lpm,
            prepared_cells,
            self._tail_probability,
        )


def convolve_legacy_tracerlpm_cells(
    tracer: ConvolutionTracerProtocol,
    sample_date: float,
    lpm: object,
    *,
    subdivisions: int = 16,
    tail_probability: float = 1.0e-12,
) -> LegacyTracerLpmCellResult:
    """Integrate explicit constant history cells with exact LPM bin masses.

    The tracer response is sampled at the midpoint of each age subcell. The
    probability carried by that subcell is obtained from exact CDF differences.
    When the tracer explicitly extends its oldest value, the remaining old tail
    is integrated in probability space with Gauss--Legendre quadrature.
    """
    if (
        isinstance(subdivisions, bool)
        or not isinstance(subdivisions, int)
        or subdivisions < 1
    ):
        raise ConvolutionError("subdivisions must be an integer >= 1")
    if not 0.0 < tail_probability < 1.0:
        raise ConvolutionError("tail_probability must lie strictly between 0 and 1")
    try:
        date = float(sample_date)
    except (TypeError, ValueError) as exc:
        raise ConvolutionError("sample date must be finite and numeric") from exc
    if not math.isfinite(date):
        raise ConvolutionError("sample date must be finite and numeric")
    dates = _validated_history_dates(tracer)
    prepared_cells = _prepare_finite_history_cells(
        tracer,
        date,
        dates,
        subdivisions,
    )
    return _convolve_prepared_history_cells(
        tracer,
        date,
        float(dates[0]),
        lpm,
        prepared_cells,
        tail_probability,
    )


__all__ = [
    "LegacyTracerLpmCellResult",
    "LegacyTracerLpmDmResult",
    "LegacyTracerLpmEvaluator",
    "convolve_legacy_tracerlpm_cells",
    "convolve_legacy_tracerlpm_dm",
    "is_legacy_tracerlpm_dm_compatible",
]
