# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file is the stateful coordinator for one tracer and observation date. It
# selects the calculation required by the LPM, owns reusable prepared artifacts,
# and keeps finite-history truncation consistent across every strategy.

"""Predict one tracer concentration from one water-age distribution.

At observation date 2010, water aged 20 years is evaluated as tracer recharge
from 1990 after 20 years of travel. The LPM supplies the probability carried by
that age, or by an interval of ages, and convolution averages the corresponding
tracer responses.

This module owns date validation, finite-window semantics, cache lifetime, and
strategy dispatch. ``tracer_grid`` samples the tracer, ``continuous_integration``
combines that grid with continuous LPM mass, and point-mass strategies evaluate
the tracer directly.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, cast, overload, runtime_checkable

import numpy as np
import numpy.typing as npt
import pandas as pd

from pyages.config.runtime import subdivide_interval
from pyages.convolution._piecewise_uniform import (
    PreparedPiecewiseUniformBasis,
    piecewise_uniform_state,
    prepare_piecewise_uniform_basis,
)
from pyages.convolution.continuous_integration import (
    CdfMomentProvider,
    ConvolutionDiagnostics,
    PreparedIntegrationKernel,
    convolve_prepared_grid,
    prepare_integration_kernel,
    window_mass_from_provider,
)
from pyages.convolution.errors import ConvolutionError
from pyages.convolution.legacy_tracerlpm import LegacyTracerLpmEvaluator
from pyages.convolution.settings import (
    DEFAULT_CONVOLUTION_SETTINGS,
    ConvolutionSettings,
)
from pyages.convolution.tracer_grid import (
    PreparedTracerGrid,
    evaluate_tracer_response,
    prepare_tracer_grid,
)
from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.tracer.protocols import ConvolutionTracerProtocol


@runtime_checkable
class _DiracTimeProvider(Protocol):
    """Structural contract for a model containing one exact age."""

    def get_dirac_time(self) -> float:
        """Return the exact water age in years."""
        ...


@runtime_checkable
class _DoubleDiracTimeProvider(Protocol):
    """Structural contract for a model containing two exact ages."""

    def get_dirac_double_time(self) -> Sequence[float]:
        """Return exactly two water ages in years."""
        ...


@runtime_checkable
class _ContinuousComponentMomentProvider(Protocol):
    """Structural contract for the continuous part of a mixed model."""

    def continuous_cdf_and_partial_first_moment(
        self,
        ages: npt.NDArray[np.float64],
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return cumulative mass and partial first moment at ``ages``."""
        ...


@runtime_checkable
class _WeightedComponentsProvider(Protocol):
    """Structural contract for a normalized composition of child LPMs."""

    def weighted_components(self) -> Sequence[tuple[float, LpmBase]]:
        """Return child models paired with non-negative normalized weights."""
        ...


class Convolution:
    r"""Convolve one tracer response with a transit-time distribution.

    At observation date :math:`t`, the forward model is

    .. math::

       C(t;\theta)=\int_{0}^{t-d_{min}} K(t,\tau)\,dF_\theta(\tau),

    where :math:`\tau` is water age in years, :math:`K` is the complete tracer
    response returned by
    ``ConvolutionTracerProtocol.get_concentration(t - tau, tau)``,
    :math:`d_{min}` is ``tracer.datemin``, and :math:`F_\theta` is the LPM
    probability measure. ``K`` includes any tracer-specific decay or production
    and retains the tracer concentration unit.

    The LPM's ``convolution_strategy`` selects one calculation:

    * ``CONTINUOUS`` combines a cached tracer grid with exact CDF masses and
      partial first moments;
    * ``DIRAC`` evaluates one exact age;
    * ``DIRAC_DOUBLE`` mixes two exact ages;
    * ``MIXED_DIRAC_CONTINUOUS`` mixes one exact age and one continuous law;
    * ``PIECEWISE_UNIFORM`` combines cached responses from fixed age classes;
    * ``MIXTURE`` evaluates each child through its own strategy, then applies
      the declared component weights.

    The finite window ``[0, t - tracer.datemin]`` includes both endpoints. LPM
    mass older than the first available recharge date contributes zero and is
    not redistributed over younger ages. Continuous LPMs use exact bin masses
    and partial first moments on a cached tracer-driven grid; Dirac masses use
    direct lookups.

    Attributes
    ----------
    tracer : ConvolutionTracerProtocol
        Response law that maps recharge date and water age to concentration.
    date : float
        Finite decimal year at which the sample is observed.

    Examples
    --------
    >>> from pyages.convolution import Convolution
    >>> from pyages.lpm import build_lpm
    >>> from pyages.tracer.simple_tracers import ConstantTracer
    >>> tracer = ConstantTracer(concentration=5.0, datemin=1900.0)
    >>> lpm = build_lpm("dirac")
    >>> conv = Convolution(tracer, date=2010.0)
    >>> conv.convolve(lpm)
    5.0
    >>> conv.window_mass(lpm)
    1.0

    See Also
    --------
    pyages.convolution.settings.ConvolutionSettings
        Numerical controls whose non-default values should be reported.

    Notes
    -----
    Equations, boundary conventions, and validation links are consolidated in
    ``docs/scientific-methods.md``; implementation history and independent
    comparisons are in ``docs/convolution-method-evolution-report.md``.
    """

    def __init__(
        self,
        tracer: ConvolutionTracerProtocol,
        date: float = 2010,
        grid_settings: ConvolutionSettings | None = None,
    ) -> None:
        """Bind one tracer and one observation date to a forward evaluator.

        Parameters
        ----------
        tracer : ConvolutionTracerProtocol
            Data-backed or formula-based response satisfying the convolution
            tracer protocol.
        date : float
            Finite decimal year at which convolution will be computed. It must
            not precede the tracer's ``datemin``.
        grid_settings : ConvolutionSettings, optional
            Numerical controls for tracer-grid preparation and integration. If
            omitted, use :data:`DEFAULT_CONVOLUTION_SETTINGS`.

        Raises
        ------
        TypeError
            If ``tracer`` does not satisfy the convolution tracer protocol.
        ValueError
            If ``date`` is non-numeric, non-finite, or earlier than
            ``tracer.datemin``.
        """
        if not isinstance(tracer, ConvolutionTracerProtocol):
            raise TypeError(
                "tracer must implement the ConvolutionTracerProtocol contract"
            )
        self._tracer: ConvolutionTracerProtocol = tracer
        self._date = self._validated_observation_date(date)
        self._grid_settings = grid_settings or DEFAULT_CONVOLUTION_SETTINGS
        self._legacy_tracerlpm = (
            LegacyTracerLpmEvaluator(
                tracer,
                self._date,
                tail_probability=(
                    self._grid_settings.extended_history_tail_probability
                ),
            )
            if self._grid_settings.integration_backend == "legacy_tracerlpm_dm"
            else None
        )
        self._prepared_grid: PreparedTracerGrid | None = None
        self._prepared_integration_kernel: PreparedIntegrationKernel | None = None
        self._prepared_piecewise_uniform_basis: PreparedPiecewiseUniformBasis | None = (
            None
        )
        self._last_diagnostics: ConvolutionDiagnostics | None = None

    @property
    def tracer(self) -> ConvolutionTracerProtocol:
        """Return the tracer response bound to this evaluator."""
        return self._tracer

    @property
    def date(self) -> float:
        """Return the decimal year at which the sample is observed."""
        return self._date

    @date.setter
    def date(self, value: float) -> None:
        """Set the observation date and invalidate date-dependent state."""
        validated = self._validated_observation_date(value)
        if validated != self._date:
            # Both the response grid and diagnostics describe one specific
            # observation date and must never leak into the next evaluation.
            self._date = validated
            self._prepared_grid = None
            self._prepared_integration_kernel = None
            self._prepared_piecewise_uniform_basis = None
            if self._legacy_tracerlpm is not None:
                self._legacy_tracerlpm = self._legacy_tracerlpm.with_sample_date(
                    validated
                )
            self._last_diagnostics = None

    def _validated_observation_date(self, value: float) -> float:
        """Return a finite numeric date at or after the tracer history start."""
        if isinstance(value, (bool, np.bool_, str, bytes)) or not np.isscalar(value):
            raise ValueError("observation date must be a finite numeric value")
        try:
            date = float(cast(float, value))
            datemin = float(self._tracer.datemin)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "observation date and tracer.datemin must be numeric"
            ) from exc
        if not np.isfinite(date):
            raise ValueError("observation date must be finite")
        if not np.isfinite(datemin):
            raise ValueError("tracer.datemin must be finite")
        if date < datemin:
            raise ValueError(
                f"observation date={date} must be >= tracer.datemin={datemin}"
            )
        return date

    def _window_upper_age(self) -> float:
        """Return the validated upper age of the available tracer window."""
        try:
            date = self._validated_observation_date(self._date)
        except ValueError as exc:
            raise ConvolutionError(f"Invalid convolution window: {exc}") from exc
        return date - float(self._tracer.datemin)

    def _extends_oldest(self) -> bool:
        """Whether the tracer explicitly continues its oldest history value."""
        return bool(getattr(self._tracer, "extends_oldest", False))

    def _extended_upper_age(self, lpm: LpmBase) -> float:
        """Return a finite numerical age cap for an explicitly extended history."""
        try:
            upper = float(
                np.asarray(
                    lpm.cdf_inv(
                        1.0 - self._grid_settings.extended_history_tail_probability
                    )
                )
            )
        except (TypeError, ValueError, NotImplementedError) as exc:
            raise ConvolutionError(
                f"LPM '{lpm.name}' must provide a finite inverse CDF when the "
                "tracer extends its oldest history value"
            ) from exc
        if not np.isfinite(upper) or upper < 0.0:
            raise ConvolutionError(
                f"LPM '{lpm.name}' returned an invalid remote-past age {upper}"
            )
        return max(upper, self._window_upper_age())

    def _dirac_age_in_window(self, time: float) -> tuple[float, bool]:
        """Validate a point-mass age and report whether it is represented."""
        try:
            age = float(time)
        except (TypeError, ValueError) as exc:
            raise ConvolutionError("Dirac age must be finite and numeric") from exc
        if not np.isfinite(age):
            raise ConvolutionError("Dirac age must be finite")
        represented = age >= 0.0 and (
            self._extends_oldest() or age <= self._window_upper_age()
        )
        return age, represented

    @staticmethod
    def _mixture_rate(lpm: LpmBase) -> float:
        """Return the ``rate`` assigned to a first or Dirac component."""
        try:
            rate = float(lpm.p["rate"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ConvolutionError(
                f"LPM '{lpm.name}' must provide a numeric 'rate' parameter"
            ) from exc
        if not np.isfinite(rate) or not 0.0 <= rate <= 1.0:
            raise ConvolutionError(
                f"LPM '{lpm.name}' rate must be finite and in [0, 1]"
            )
        return rate

    @staticmethod
    def _require_moment_provider(
        lpm: LpmBase,
        provider: object | None,
        distribution_name: str,
    ) -> CdfMomentProvider:
        """Return a concrete vectorized CDF/partial-moment provider.

        Merely inheriting :class:`LpmBase`'s placeholder is not sufficient for
        continuous convolution; the distribution must override the method.
        """
        if provider is None:
            provider = getattr(lpm, "cdf_and_partial_first_moment", None)
        inherited_stub = (
            getattr(provider, "__func__", None) is LpmBase.cdf_and_partial_first_moment
        )
        if not callable(provider) or inherited_stub:
            raise ConvolutionError(
                f"Continuous LPM '{distribution_name}' must implement "
                "cdf_and_partial_first_moment()"
            )
        return cast(CdfMomentProvider, provider)

    @staticmethod
    def _dirac_time(lpm: LpmBase) -> float:
        """Return one exact age or reject a mismatched strategy contract."""
        if not isinstance(lpm, _DiracTimeProvider):
            raise ConvolutionError(
                f"LPM '{lpm.name}' declares a Dirac strategy but does not "
                "implement get_dirac_time()"
            )
        return lpm.get_dirac_time()

    @staticmethod
    def _double_dirac_times(lpm: LpmBase) -> tuple[float, float]:
        """Return two exact ages or reject a mismatched strategy contract."""
        if not isinstance(lpm, _DoubleDiracTimeProvider):
            raise ConvolutionError(
                f"LPM '{lpm.name}' declares a double-Dirac strategy but does not "
                "implement get_dirac_double_time()"
            )
        try:
            ages = tuple(lpm.get_dirac_double_time())
        except TypeError as exc:
            raise ConvolutionError(
                f"LPM '{lpm.name}' get_dirac_double_time() must return two ages"
            ) from exc
        if len(ages) != 2:
            raise ConvolutionError(
                f"LPM '{lpm.name}' get_dirac_double_time() must return two ages"
            )
        return ages

    @staticmethod
    def _continuous_component_provider(lpm: LpmBase) -> CdfMomentProvider:
        """Return the mixed model's continuous provider or reject its contract."""
        if not isinstance(lpm, _ContinuousComponentMomentProvider):
            raise ConvolutionError(
                f"LPM '{lpm.name}' declares a mixed Dirac/continuous strategy "
                "but does not implement continuous_cdf_and_partial_first_moment()"
            )
        return lpm.continuous_cdf_and_partial_first_moment

    @staticmethod
    def _weighted_components(lpm: LpmBase) -> tuple[tuple[float, LpmBase], ...]:
        """Return at least two child LPMs whose finite weights sum to one."""
        if not isinstance(lpm, _WeightedComponentsProvider):
            raise ConvolutionError(
                f"LPM '{lpm.name}' declares a mixture strategy but does not "
                "implement weighted_components()"
            )
        try:
            components = tuple(lpm.weighted_components())
        except (TypeError, ValueError) as exc:
            raise ConvolutionError(
                f"LPM '{lpm.name}' returned invalid weighted components"
            ) from exc
        if len(components) < 2:
            raise ConvolutionError(
                f"LPM '{lpm.name}' mixture must contain at least two components"
            )
        weights: list[float] = []
        for index, item in enumerate(components, start=1):
            if not isinstance(item, tuple) or len(item) != 2:
                raise ConvolutionError(
                    f"LPM '{lpm.name}' mixture component #{index} must be "
                    "a (weight, LPM) pair"
                )
            raw_weight, component = item
            try:
                weight = float(raw_weight)
            except (TypeError, ValueError) as exc:
                raise ConvolutionError(
                    f"LPM '{lpm.name}' mixture weight #{index} must be numeric"
                ) from exc
            if not np.isfinite(weight) or weight < 0.0:
                raise ConvolutionError(
                    f"LPM '{lpm.name}' mixture weight #{index} must be finite "
                    "and non-negative"
                )
            if not isinstance(component, LpmBase):
                raise ConvolutionError(
                    f"LPM '{lpm.name}' mixture component #{index} is not an LPM"
                )
            weights.append(weight)
        if not np.isclose(sum(weights), 1.0, rtol=0.0, atol=1.0e-12):
            raise ConvolutionError(f"LPM '{lpm.name}' mixture weights must sum to one")
        return components

    def _prepare_tracer_grid(self, lpm: LpmBase | None = None) -> PreparedTracerGrid:
        """Build and cache the tracer-only adaptive grid.

        Because no LPM state enters grid construction, the result is reusable
        across parameter proposals and even across different continuous LPMs.
        """
        maximum_age = self._window_upper_age()
        if self._extends_oldest():
            if lpm is None:
                raise ConvolutionError(
                    "preparing an extended recharge history requires an LPM"
                )
            maximum_age = self._extended_upper_age(lpm)
        grid = prepare_tracer_grid(
            self._tracer,
            self._date,
            maximum_age,
            settings=self._grid_settings,
        )
        self._prepared_grid = grid
        self._prepared_integration_kernel = prepare_integration_kernel(
            grid,
            self._grid_settings,
        )
        self._prepared_piecewise_uniform_basis = None
        return grid

    def _prepare_piecewise_uniform_basis(
        self,
        lpm: LpmBase,
    ) -> PreparedPiecewiseUniformBasis:
        """Build or reuse unit-mass responses for one fixed bin geometry."""
        edges, _fractions = piecewise_uniform_state(lpm)
        grid = self._prepared_grid
        if grid is None or grid.date != self._date:
            grid = self._prepare_tracer_grid(lpm)
        basis = self._prepared_piecewise_uniform_basis
        if basis is None or not basis.matches(edges):
            basis = prepare_piecewise_uniform_basis(
                grid,
                edges,
                lpm.name,
                self._grid_settings,
            )
            self._prepared_piecewise_uniform_basis = basis
        return basis

    def _convolve_piecewise_uniform(self, lpm: LpmBase) -> float:
        """Combine cached unit-mass responses with the LPM's current fractions."""
        edges, fractions = piecewise_uniform_state(lpm)
        basis = self._prepared_piecewise_uniform_basis
        if basis is None or not basis.matches(edges):
            basis = self._prepare_piecewise_uniform_basis(lpm)
        result, diagnostics = basis.convolve(
            fractions,
            lpm.name,
            self._grid_settings,
        )
        self._last_diagnostics = diagnostics
        return result

    def _convolve_continuous(
        self,
        lpm: LpmBase,
        *,
        cdf_moment_provider: CdfMomentProvider | None = None,
        distribution_name: str | None = None,
    ) -> float:
        """Convolve a continuous law using exact bin masses and first moments.

        The prepared tracer grid is rebuilt only when absent or stale. The LPM
        provider is evaluated afterward, so repeated calibration proposals
        reuse the same tracer evaluations.
        """
        if self._legacy_tracerlpm is not None:
            legacy = self._legacy_tracerlpm.convolve(lpm)
            if legacy is not None:
                self._last_diagnostics = ConvolutionDiagnostics(
                    window_mass=legacy.represented_mass,
                    n_bins=legacy.diagnostic_bins,
                    min_weight=0.0,
                    clipped_weight_count=0,
                )
                return legacy.concentration

        grid = self._prepared_grid
        required_upper = (
            self._extended_upper_age(lpm)
            if self._extends_oldest()
            else self._window_upper_age()
        )
        if (
            grid is None
            or grid.date != self._date
            or not np.isclose(
                float(grid.edges[-1]),
                required_upper,
                rtol=0.0,
                atol=max(1.0e-12, 1.0e-12 * required_upper),
            )
        ):
            grid = self._prepare_tracer_grid(lpm)
        kernel = self._prepared_integration_kernel
        if kernel is None:
            kernel = prepare_integration_kernel(grid, self._grid_settings)
            self._prepared_integration_kernel = kernel
        distribution_name = distribution_name or lpm.name
        cdf_moment_provider = self._require_moment_provider(
            lpm,
            cdf_moment_provider,
            distribution_name,
        )
        if grid.edges.size == 1:
            # ``date == datemin`` leaves a valid but empty age window.
            self._last_diagnostics = ConvolutionDiagnostics(0.0, 0, 0.0, 0)
            return 0.0
        result, diagnostics = convolve_prepared_grid(
            grid,
            cdf_moment_provider,
            distribution_name,
            self._grid_settings,
            kernel,
        )
        self._last_diagnostics = diagnostics
        return result

    def window_mass(self, lpm: LpmBase) -> float:
        """Return probability mass in the closed available-age window.

        The window is ``[0, date - tracer.datemin]`` years. Mass outside this
        window is excluded from :meth:`convolve` and is not renormalized, so
        values below one quantify truncation by the available tracer chronicle.
        A result of ``0.82`` means that 82% of the LPM is represented and that
        the older 18% contributes zero to the predicted concentration.

        Continuous strategies use the same provider validation as
        :meth:`convolve`, but do not need to prepare or evaluate a tracer grid.
        """
        if self._extends_oldest():
            return 1.0
        tmax = self._window_upper_age()
        strategy = lpm.convolution_strategy
        if strategy == ConvolutionStrategy.MIXTURE:
            return float(
                sum(
                    weight * self.window_mass(component)
                    for weight, component in self._weighted_components(lpm)
                )
            )
        if strategy == ConvolutionStrategy.DIRAC:
            _, represented = self._dirac_age_in_window(self._dirac_time(lpm))
            return float(represented)
        if strategy == ConvolutionStrategy.DIRAC_DOUBLE:
            first, second = self._double_dirac_times(lpm)
            rate = self._mixture_rate(lpm)
            _, first_represented = self._dirac_age_in_window(first)
            _, second_represented = self._dirac_age_in_window(second)
            return rate * float(first_represented) + (1.0 - rate) * float(
                second_represented
            )
        if strategy == ConvolutionStrategy.MIXED_DIRAC_CONTINUOUS:
            rate = self._mixture_rate(lpm)
            _, represented = self._dirac_age_in_window(self._dirac_time(lpm))
            provider = self._require_moment_provider(
                lpm,
                self._continuous_component_provider(lpm),
                f"{lpm.name} continuous component",
            )
            continuous_mass = window_mass_from_provider(
                provider,
                tmax,
                f"{lpm.name} continuous component",
                self._grid_settings,
            )
            return rate * float(represented) + (1.0 - rate) * continuous_mass
        if strategy == ConvolutionStrategy.PIECEWISE_UNIFORM:
            edges, fractions = piecewise_uniform_state(lpm)
            represented_by_bin = np.clip(
                (tmax - edges[:-1]) / np.diff(edges),
                0.0,
                1.0,
            )
            return float(np.dot(fractions, represented_by_bin))
        if strategy != ConvolutionStrategy.CONTINUOUS:
            raise ConvolutionError(
                f"Unsupported convolution strategy {strategy!r} for LPM '{lpm.name}'"
            )
        provider = self._require_moment_provider(lpm, None, lpm.name)
        return window_mass_from_provider(
            provider,
            tmax,
            lpm.name,
            self._grid_settings,
        )

    @property
    def diagnostics(self) -> ConvolutionDiagnostics | None:
        """Return integration details from the latest grid-based calculation.

        Direct Dirac calculations return ``None`` because they use no grid.
        :meth:`window_mass` remains available for every strategy.
        """
        return self._last_diagnostics

    @property
    def prepared_grid(self) -> PreparedTracerGrid | None:
        """Return the cached read-only tracer grid, or ``None`` before use."""
        return self._prepared_grid

    @property
    def grid_settings(self) -> ConvolutionSettings:
        """Return the immutable tracer-grid settings used by this instance."""
        return self._grid_settings

    def clone_prepared(self) -> Convolution:
        """Return a fresh evaluator that reuses the immutable grid and basis.

        The clone keeps the same read-only tracer input, observation date, grid
        settings, prepared tracer grid, and optional piecewise-uniform basis.
        It receives its own mutable diagnostic slot, so evaluating one clone
        cannot overwrite the diagnostics of another chain. Changing a clone's
        date still invalidates only that clone's cached numerical state.

        This operation is intended for independent calibration workers that
        target exactly the same scientific inputs. It avoids rebuilding grids
        while preserving the per-worker mutable state required by samplers.
        """
        clone = Convolution(
            self._tracer,
            date=self._date,
            grid_settings=self._grid_settings,
        )
        clone._prepared_grid = self._prepared_grid
        clone._prepared_integration_kernel = self._prepared_integration_kernel
        clone._prepared_piecewise_uniform_basis = self._prepared_piecewise_uniform_basis
        if self._legacy_tracerlpm is not None:
            clone._legacy_tracerlpm = self._legacy_tracerlpm.clone_prepared()
        return clone

    def _convolution_dirac(self, lpm: LpmBase) -> float:
        """Evaluate the tracer once at a single exact water age."""
        return self._dirac_concentration(self._dirac_time(lpm))

    def _dirac_concentration(self, time: float) -> float:
        """Return a point-mass contribution only inside the tracer window."""
        age, represented = self._dirac_age_in_window(time)
        if not represented:
            return 0.0
        return float(
            evaluate_tracer_response(
                self._tracer,
                self._date,
                np.array([age]),
            )[0]
        )

    def _convolution_dirac_double(self, lpm: LpmBase) -> float:
        """Evaluate two exact ages and mix their represented contributions.

        Each age is checked against the finite tracer window independently. If
        only one age is represented, the other retains its weight but
        contributes zero.
        """
        rate = self._mixture_rate(lpm)
        time1, time2 = self._double_dirac_times(lpm)
        convol1 = self._dirac_concentration(time1)
        convol2 = self._dirac_concentration(time2)
        return rate * convol1 + (1.0 - rate) * convol2

    def _convolve_mixed_dirac_continuous(self, lpm: LpmBase) -> float:
        """Combine one exact-age response with one continuous response.

        ``rate`` weights the Dirac component. The continuous provider is
        normalized on its own, so each mixture weight is applied exactly once.
        Diagnostics are then rebuilt for the complete mixture.
        """
        rate = self._mixture_rate(lpm)
        dirac_part = self._convolution_dirac(lpm)
        # The model's ordinary PDF already contains the continuous weight. This
        # provider is normalized to unit mass, so apply ``1 - rate`` only after
        # integrating it.
        continuous_part = self._convolve_continuous(
            lpm,
            cdf_moment_provider=self._continuous_component_provider(lpm),
            distribution_name=f"{lpm.name} continuous component",
        )
        continuous_diagnostics = self._last_diagnostics
        if continuous_diagnostics is None:
            raise ConvolutionError("Continuous mixture diagnostics are missing")
        _, represented = self._dirac_age_in_window(self._dirac_time(lpm))
        dirac_mass = float(represented)
        # Diagnostics must describe the full mixture, not just the continuous
        # helper call that populated ``_last_diagnostics`` above.
        self._last_diagnostics = ConvolutionDiagnostics(
            window_mass=(
                rate * dirac_mass + (1.0 - rate) * continuous_diagnostics.window_mass
            ),
            n_bins=continuous_diagnostics.n_bins,
            min_weight=(1.0 - rate) * continuous_diagnostics.min_weight,
            clipped_weight_count=continuous_diagnostics.clipped_weight_count,
        )
        return rate * dirac_part + (1.0 - rate) * continuous_part

    def _convolve_mixture(self, lpm: LpmBase) -> float:
        """Evaluate every child LPM and apply each component weight once.

        A child may be continuous, point-mass, piecewise uniform, or itself a
        mixture. The final ``window_mass`` is their weighted represented mass;
        grid-specific diagnostic fields summarize only children that used an
        integration grid.
        """
        concentration = 0.0
        window_mass = 0.0
        diagnostics: list[tuple[float, ConvolutionDiagnostics]] = []
        for weight, component in self._weighted_components(lpm):
            component_result = self._convolve_once(component)
            component_diagnostics = self._last_diagnostics
            component_mass = (
                self.window_mass(component)
                if component_diagnostics is None
                else component_diagnostics.window_mass
            )
            concentration += weight * component_result
            window_mass += weight * component_mass
            if component_diagnostics is not None:
                diagnostics.append((weight, component_diagnostics))

        if diagnostics:
            self._last_diagnostics = ConvolutionDiagnostics(
                window_mass=window_mass,
                n_bins=max(item.n_bins for _weight, item in diagnostics),
                min_weight=min(
                    weight * item.min_weight for weight, item in diagnostics
                ),
                clipped_weight_count=sum(
                    item.clipped_weight_count for _weight, item in diagnostics
                ),
            )
        else:
            self._last_diagnostics = None
        return concentration

    @overload
    def prepare(self, lpm: None = None) -> PreparedTracerGrid: ...

    @overload
    def prepare(self, lpm: LpmBase) -> PreparedTracerGrid | None: ...

    def prepare(self, lpm: LpmBase | None = None) -> PreparedTracerGrid | None:
        """Build reusable numerical state before repeated LPM evaluation.

        The tracer grid is independent of LPM parameters. Passing a
        piecewise-uniform LPM also prepares its fixed-bin basis, so a later
        calibration loop only changes probability weights. When a supplied LPM
        is accepted by the opt-in legacy backend, that backend owns the prepared
        state and this method returns ``None``. Calling without an LPM always
        returns the prepared tracer grid.
        """
        if (
            lpm is not None
            and self._legacy_tracerlpm is not None
            and self._legacy_tracerlpm.prepare(lpm)
        ):
            # The historical DM loop owns its model-dependent grid. Other
            # strategies prepare lazily if a mixed model later requests them.
            self._prepared_grid = None
            self._prepared_integration_kernel = None
            self._prepared_piecewise_uniform_basis = None
            return None
        grid = self._prepare_tracer_grid(lpm)
        if (
            lpm is not None
            and lpm.convolution_strategy == ConvolutionStrategy.PIECEWISE_UNIFORM
        ):
            self._prepare_piecewise_uniform_basis(lpm)
        return grid

    def _convolve_once(self, lpm: LpmBase) -> float:
        """Dispatch the LPM to exactly one declared calculation strategy."""
        self._last_diagnostics = None
        strategy = lpm.convolution_strategy

        if strategy == ConvolutionStrategy.CONTINUOUS:
            return self._convolve_continuous(lpm)
        if strategy == ConvolutionStrategy.PIECEWISE_UNIFORM:
            return self._convolve_piecewise_uniform(lpm)
        if strategy == ConvolutionStrategy.DIRAC:
            return self._convolution_dirac(lpm)
        if strategy == ConvolutionStrategy.DIRAC_DOUBLE:
            return self._convolution_dirac_double(lpm)
        if strategy == ConvolutionStrategy.MIXED_DIRAC_CONTINUOUS:
            return self._convolve_mixed_dirac_continuous(lpm)
        if strategy == ConvolutionStrategy.MIXTURE:
            return self._convolve_mixture(lpm)
        raise ConvolutionError(
            f"Unsupported convolution strategy {strategy!r} for LPM '{lpm.name}'"
        )

    def convolve(self, lpm: LpmBase) -> float:
        """Compute tracer concentration at the configured observation date.

        The LPM's ``convolution_strategy`` selects the algorithm. The result has
        the tracer's concentration unit. Ages and dates are decimal years, and
        probability older than ``date - tracer.datemin`` contributes zero
        without renormalization. For a constant tracer of concentration ``5``,
        the result is ``5 * window_mass(lpm)`` and equals 5 only when the full
        LPM support is represented.

        Parameters
        ----------
        lpm : LpmBase
            Water-age probability model to combine with the tracer response.

        Returns
        -------
        float
            Predicted concentration in ``tracer.unit`` when that attribute is
            available.
        """
        result = float(self._convolve_once(lpm))
        if not np.isfinite(result):
            raise ConvolutionError(
                f"Convolution of tracer '{self._tracer.name}' with LPM '{lpm.name}' "
                "returned a non-finite value"
            )
        return result

    def convolve_date_range(
        self,
        lpm: LpmBase,
        date1: float,
        date2: float,
        *,
        resolution: int = 50,
    ) -> pd.DataFrame:
        """Compute convolution over a range without changing :attr:`date`.

        The interval includes both endpoints. With ``date1=2000``,
        ``date2=2005``, and ``resolution=5``, the result contains six annual
        rows. The evaluator's original date, prepared caches, and diagnostics
        are restored before return, including after an exception.

        Parameters
        ----------
        lpm : LpmBase
            Water-age probability model used at every date.
        date1 : float
            Start date (year).
        date2 : float
            End date (year).
        resolution : int
            Number of equal intervals; the returned frame has one additional
            row because both endpoints are included. Booleans and non-integral
            values are rejected.

        Returns
        -------
        pandas.DataFrame
            Columns ``date``, ``concentration``, and ``element`` in ascending
            subdivision order from ``date1`` to ``date2``.

        Raises
        ------
        ValueError
            If either date is non-finite or precedes the tracer history, or if
            ``resolution`` is not an integer greater than or equal to one.
        """
        start = self._validated_observation_date(date1)
        end = self._validated_observation_date(date2)
        try:
            dates = subdivide_interval(start, end, resolution)
        except ValueError as exc:
            raise ValueError(f"resolution must be an integer >= 1: {exc}") from exc
        original_date = self._date
        original_grid = self._prepared_grid
        original_integration_kernel = self._prepared_integration_kernel
        original_piecewise_uniform_basis = self._prepared_piecewise_uniform_basis
        original_legacy_tracerlpm = self._legacy_tracerlpm
        original_diagnostics = self._last_diagnostics
        try:
            concentrations = []
            for sample_date in dates:
                self.date = float(sample_date)
                concentrations.append(self.convolve(lpm))
        finally:
            # Date-range evaluation is observational: restore the complete
            # cache/diagnostic state even if one intermediate date fails.
            self._date = original_date
            self._prepared_grid = original_grid
            self._prepared_integration_kernel = original_integration_kernel
            self._prepared_piecewise_uniform_basis = original_piecewise_uniform_basis
            self._legacy_tracerlpm = original_legacy_tracerlpm
            self._last_diagnostics = original_diagnostics
        return pd.DataFrame(
            {
                "date": dates,
                "concentration": concentrations,
                "element": self._tracer.name,
            }
        )


__all__ = ["Convolution"]
