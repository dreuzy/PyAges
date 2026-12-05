# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Regression tests for the explicit historical TracerLPM compatibility mode."""

import math
from pathlib import Path

import numpy as np
import pytest

import pyages.convolution.legacy_tracerlpm as legacy_tracerlpm
from pyages.convolution import (
    Convolution,
    ConvolutionError,
    convolve_legacy_tracerlpm_dm,
)
from pyages.convolution.settings import ConvolutionSettings
from pyages.lpm.models.exponential import ExponentialLpm
from pyages.lpm.models.inverse_gaussian import InverseGaussianLpm
from pyages.tracer.tracer_from_data import Tracer

LPM_DATA = Path(__file__).resolve().parents[2] / "data_core" / "data_lpm"


def _tracer(
    root: Path,
    values: tuple[float, float, float],
    *,
    outside_oldest: str,
) -> Tracer:
    directory = root / "history"
    directory.mkdir(parents=True)
    (directory / "history.yaml").write_text(
        "unit: test\nrecharge: true\nsampling: left_cell\n"
        f"outside_oldest: {outside_oldest}\n",
        encoding="utf-8",
    )
    (directory / "recharge.csv").write_text(
        f"date,concentration\n2000,{values[0]}\n2001,{values[1]}\n2002,{values[2]}\n",
        encoding="utf-8",
    )
    return Tracer(root, "history")


def test_extended_oldest_history_represents_the_continuous_tail(tmp_path) -> None:
    finite = _tracer(tmp_path / "finite", (10.0, 10.0, 10.0), outside_oldest="zero")
    extended = _tracer(
        tmp_path / "extended",
        (10.0, 10.0, 10.0),
        outside_oldest="extend_oldest",
    )
    lpm = ExponentialLpm(mu=50.0, directory_lpm=LPM_DATA)

    finite_value = Convolution(finite, date=2002.0).convolve(lpm)
    extended_convolution = Convolution(extended, date=2002.0)
    extended_value = extended_convolution.convolve(lpm)

    assert finite_value < 1.0
    assert extended_value == pytest.approx(10.0, rel=2.0e-5)
    assert extended_convolution.window_mass(lpm) == pytest.approx(1.0)

    legacy_cells = Convolution(
        extended,
        date=2002.0,
        grid_settings=ConvolutionSettings(integration_backend="legacy_tracerlpm_dm"),
    )
    assert legacy_cells.convolve(lpm) == pytest.approx(10.0, rel=2.0e-5)
    assert legacy_cells.diagnostics is not None
    assert legacy_cells.diagnostics.window_mass == pytest.approx(1.0, abs=2.0e-12)


def test_legacy_dm_backend_is_explicit_and_exposes_numerical_trace(tmp_path) -> None:
    tracer = _tracer(
        tmp_path / "legacy",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    lpm = InverseGaussianLpm(mu=1.0, sigma=0.5, directory_lpm=LPM_DATA)
    direct = convolve_legacy_tracerlpm_dm(tracer, 2002.5, lpm)
    settings = ConvolutionSettings(integration_backend="legacy_tracerlpm_dm")
    convolution = Convolution(tracer, date=2002.5, grid_settings=settings)

    routed = convolution.convolve(lpm)

    assert routed == pytest.approx(direct.concentration, rel=0.0, abs=1.0e-14)
    assert direct.internal_step_years == pytest.approx(1.0 / 12.0)
    assert direct.used_internal_bins > 0
    assert 0.0 < direct.represented_mass <= 1.0
    assert np.isfinite(direct.concentration)
    assert convolution.diagnostics is not None
    assert convolution.diagnostics.n_bins == direct.used_internal_bins


def test_legacy_dm_backend_reuses_parameter_independent_tracer_response(
    tmp_path, monkeypatch
) -> None:
    tracer = _tracer(
        tmp_path / "cached_dm",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    calls = 0
    original = tracer.get_concentration

    def counted(date, time):
        nonlocal calls
        calls += 1
        return original(date, time)

    monkeypatch.setattr(tracer, "get_concentration", counted)
    lpm = InverseGaussianLpm(mu=1.0, sigma=0.5, directory_lpm=LPM_DATA)
    convolution = Convolution(
        tracer,
        date=2002.5,
        grid_settings=ConvolutionSettings(integration_backend="legacy_tracerlpm_dm"),
    )

    convolution.prepare(lpm)
    calls_after_prepare = calls
    first = convolution.convolve(lpm)
    lpm.set_param_from_array([1.2, 0.6])
    second = convolution.convolve(lpm)
    calls_after_growth = calls
    third = convolution.convolve(lpm)

    assert calls_after_prepare == 1
    assert calls_after_growth <= calls_after_prepare + 1
    assert calls == calls_after_growth
    assert np.isfinite(first)
    assert np.isfinite(second)
    assert third == second


def test_legacy_history_cells_reuse_geometry_and_tracer_response(
    tmp_path, monkeypatch
) -> None:
    tracer = _tracer(
        tmp_path / "cached_cells",
        (1.0, 4.0, 2.0),
        outside_oldest="zero",
    )
    calls = 0
    original = tracer.get_concentration

    def counted(date, time):
        nonlocal calls
        calls += 1
        return original(date, time)

    monkeypatch.setattr(tracer, "get_concentration", counted)
    lpm = ExponentialLpm(mu=10.0, directory_lpm=LPM_DATA)
    convolution = Convolution(
        tracer,
        date=2002.5,
        grid_settings=ConvolutionSettings(integration_backend="legacy_tracerlpm_dm"),
    )

    convolution.prepare(lpm)
    calls_after_prepare = calls
    first = convolution.convolve(lpm)
    lpm.set_param_from_array([12.0])
    second = convolution.convolve(lpm)

    assert calls_after_prepare == 1
    assert calls == calls_after_prepare
    assert np.isfinite(first)
    assert np.isfinite(second)


def test_legacy_prepared_clone_reuses_immutable_response_arrays(
    tmp_path, monkeypatch
) -> None:
    tracer = _tracer(
        tmp_path / "cloned_dm",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    calls = 0
    original = tracer.get_concentration

    def counted(date, time):
        nonlocal calls
        calls += 1
        return original(date, time)

    monkeypatch.setattr(tracer, "get_concentration", counted)
    lpm = InverseGaussianLpm(mu=1.0, sigma=0.5, directory_lpm=LPM_DATA)
    convolution = Convolution(
        tracer,
        date=2002.5,
        grid_settings=ConvolutionSettings(integration_backend="legacy_tracerlpm_dm"),
    )
    convolution.prepare(lpm)
    clone = convolution.clone_prepared()
    calls_after_prepare = calls

    original_value = convolution.convolve(lpm)
    cloned_value = clone.convolve(lpm)

    assert calls == calls_after_prepare
    assert cloned_value == original_value


def test_legacy_prepare_recurses_into_mixture_components(tmp_path, monkeypatch) -> None:
    tracer = _tracer(
        tmp_path / "mixture_dm",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    calls = 0
    original = tracer.get_concentration

    def counted(date, time):
        nonlocal calls
        calls += 1
        return original(date, time)

    class WeightedComponents:
        def __init__(self, first, second) -> None:
            self._components = ((0.4, first), (0.6, second))

        def weighted_components(self):
            return self._components

    monkeypatch.setattr(tracer, "get_concentration", counted)
    first = InverseGaussianLpm(mu=1.0, sigma=0.5, directory_lpm=LPM_DATA)
    second = InverseGaussianLpm(mu=1.2, sigma=0.6, directory_lpm=LPM_DATA)
    mixture = WeightedComponents(first, second)
    convolution = Convolution(
        tracer,
        date=2002.5,
        grid_settings=ConvolutionSettings(integration_backend="legacy_tracerlpm_dm"),
    )

    convolution.prepare(mixture)  # type: ignore[arg-type]
    calls_after_prepare = calls
    convolution.convolve(first)
    convolution.convolve(second)

    assert calls_after_prepare >= 1
    assert calls == calls_after_prepare


def _full_array_legacy_dm_reference(tracer, sample_date, lpm):
    """Preserve the pre-cache vector loop as an independent test oracle."""
    mean_age = float(lpm.p["mu"])
    sigma = float(lpm.p["sigma"])
    dispersion_parameter = 0.5 * (sigma / mean_age) ** 2
    step = 1.0 / 12.0 if dispersion_parameter < 1.0 else 1.0 / 24.0
    if mean_age >= 100.0:
        step = float(np.min(np.diff(tracer.convolution_dates)))
    year = math.floor(sample_date)
    fraction = sample_date - year
    end_date = year + math.floor(fraction / step + 1.0e-12) * step
    if math.isclose(end_date, sample_date, rel_tol=0.0, abs_tol=1.0e-12):
        end_date -= 1.0 / 12.0
    upper_quantile = float(lpm.cdf_inv(1.0 - 1.0e-12))
    maximum_age = max(mean_age + 20.0 * step, upper_quantile)
    n_bins = max(2, int(math.ceil(maximum_age / step)))
    high = np.arange(2, n_bins + 1, dtype=float) * step
    low = high - step
    mass = np.maximum(
        np.asarray(lpm.cdf(high), dtype=float)
        - np.asarray(lpm.cdf(low), dtype=float),
        0.0,
    )
    midpoint_age = high - 0.5 * step
    response = np.asarray(
        tracer.get_concentration(end_date - high, midpoint_age),
        dtype=float,
    )
    increments = response * mass
    cumulative = np.cumsum(increments)
    relative_change = np.full_like(cumulative, np.inf)
    nonzero = cumulative != 0.0
    relative_change[nonzero] = increments[nonzero] / cumulative[nonzero] * 10.0
    stopping = np.flatnonzero((high > mean_age) & (relative_change < 1.0e-6))
    last = int(stopping[0]) if stopping.size else len(cumulative) - 1
    return (
        float(cumulative[last]),
        last + 1,
        float(np.sum(mass[: last + 1])),
    )


@pytest.mark.parametrize(
    ("mean_age", "sigma"),
    [(1.0, 0.5), (25.0, 5.0), (40.0, 70.0), (120.0, 30.0)],
)
def test_chunked_legacy_dm_matches_the_original_full_array_loop(
    tmp_path, mean_age, sigma
) -> None:
    tracer = _tracer(
        tmp_path / f"reference_{mean_age}_{sigma}",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    lpm = InverseGaussianLpm(
        mu=mean_age,
        sigma=sigma,
        directory_lpm=LPM_DATA,
    )

    reference = _full_array_legacy_dm_reference(tracer, 2006.65, lpm)
    result = convolve_legacy_tracerlpm_dm(tracer, 2006.65, lpm)

    assert result.concentration == reference[0]
    assert result.used_internal_bins == reference[1]
    assert result.represented_mass == reference[2]


def test_chunk_boundaries_preserve_the_original_cumulative_rounding(
    tmp_path, monkeypatch
) -> None:
    tracer = _tracer(
        tmp_path / "small_chunks",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    lpm = InverseGaussianLpm(mu=25.0, sigma=5.0, directory_lpm=LPM_DATA)
    reference = _full_array_legacy_dm_reference(tracer, 2006.65, lpm)
    monkeypatch.setattr(legacy_tracerlpm, "_DM_CHUNK_BINS", 64)

    result = convolve_legacy_tracerlpm_dm(tracer, 2006.65, lpm)

    assert result.used_internal_bins > 64
    assert (
        result.concentration,
        result.used_internal_bins,
        result.represented_mass,
    ) == reference


def test_legacy_dm_backend_handles_nearly_deterministic_dispersion(tmp_path) -> None:
    tracer = _tracer(
        tmp_path / "narrow",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    mean_age = 9.73104756988512
    sigma = mean_age * np.sqrt(2.0e-6)
    lpm = InverseGaussianLpm(
        mu=mean_age,
        sigma=sigma,
        directory_lpm=LPM_DATA,
    )

    result = convolve_legacy_tracerlpm_dm(tracer, 2006.65, lpm)

    assert np.isfinite(result.concentration)
    assert result.used_internal_bins < 1_000
    assert 0.0 < result.represented_mass <= 1.0


def test_legacy_dm_backend_rejects_an_unsafe_fallback_grid(tmp_path) -> None:
    tracer = _tracer(
        tmp_path / "unsafe",
        (1.0, 4.0, 2.0),
        outside_oldest="extend_oldest",
    )
    lpm = InverseGaussianLpm(mu=1.0, sigma=1.0, directory_lpm=LPM_DATA)
    lpm.p["sigma"] = 1.0e9

    with pytest.raises(ConvolutionError, match="unsafe internal grid"):
        convolve_legacy_tracerlpm_dm(tracer, 2006.65, lpm)


def test_invalid_compatibility_backend_is_rejected() -> None:
    with pytest.raises(ValueError, match="integration_backend"):
        ConvolutionSettings(integration_backend="historical_guess")  # type: ignore[arg-type]
