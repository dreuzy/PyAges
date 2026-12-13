# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Analytical contracts for the PEM and physical-moment lognormal models."""

from __future__ import annotations

from typing import cast

import numpy as np
import pytest
from scipy.integrate import quad

from pyages.lpm import build_lpm
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.models.partial_exponential import PartialExponentialLpm
from tests.utils import paths as test_paths


def _model(name: str) -> LpmBase:
    return build_lpm(name, directory_lpm=str(test_paths.lpm_data_dir()))


def _scalar_pdf(model: LpmBase, age: float) -> float:
    return float(np.asarray(model.pdf(age), dtype=float))


def test_lognormal_parameters_are_physical_moments() -> None:
    model = _model("lognormal")
    model.set_param_from_array([37.0, 14.0])

    assert model.mean() == pytest.approx(37.0, rel=2e-14)
    assert model.std() == pytest.approx(14.0, rel=2e-14)
    assert model.cdf(model.cdf_inv(0.5)) == pytest.approx(0.5, abs=2e-15)


@pytest.mark.parametrize("upper", [0.0, 2.0, 20.0, 100.0, np.inf])
def test_lognormal_partial_first_moment_matches_quadrature(upper: float) -> None:
    model = _model("lognormal")
    model.set_param_from_array([20.0, 35.0])

    cdf, partial_moment = model.cdf_and_partial_first_moment(upper)
    if np.isinf(upper):
        expected = model.mean()
    else:
        expected = quad(
            lambda age: age * _scalar_pdf(model, age),
            0.0,
            upper,
            epsabs=1.0e-11,
            epsrel=1.0e-11,
        )[0]

    assert cdf == pytest.approx(model.cdf(upper), rel=2e-13, abs=2e-14)
    assert partial_moment == pytest.approx(expected, rel=2e-11, abs=2e-12)


def test_pem_support_is_derived_from_ordered_geometry_factors() -> None:
    model = cast(PartialExponentialLpm, _model("pem"))
    model.set_param_from_array([20.0, 1.25, 2.75])

    lower, upper = model.support_bounds()

    assert lower == pytest.approx(20.0 * np.log(1.25))
    assert upper == pytest.approx(20.0 * np.log(4.0))
    assert model.cdf(np.nextafter(lower, -np.inf)) == 0.0
    assert model.cdf(upper) == 1.0
    assert model.cdf_inv(0.0) == pytest.approx(lower)
    assert model.cdf_inv(1.0) == pytest.approx(upper)


def test_pem_density_is_normalized_and_moments_match_quadrature() -> None:
    model = cast(PartialExponentialLpm, _model("pem"))
    model.set_param_from_array([31.0, 1.6, 4.4])
    lower, upper = model.support_bounds()

    mass = quad(model.pdf, lower, upper, epsabs=1.0e-12, epsrel=1.0e-12)[0]
    first = quad(
        lambda age: age * _scalar_pdf(model, age),
        lower,
        upper,
        epsabs=1.0e-11,
        epsrel=1.0e-11,
    )[0]
    second = quad(
        lambda age: age**2 * _scalar_pdf(model, age),
        lower,
        upper,
        epsabs=1.0e-10,
        epsrel=1.0e-10,
    )[0]

    assert mass == pytest.approx(1.0, rel=2e-13)
    assert model.mean() == pytest.approx(first, rel=2e-13)
    assert model.std() == pytest.approx(np.sqrt(second - first**2), rel=2e-13)


def test_pem_partial_moment_is_stable_at_a_grid_edge_near_support() -> None:
    """Regress the boundary cancellation found by the audited MCMC campaign."""
    model = cast(PartialExponentialLpm, _model("pem"))
    model.set_param_from_array(
        [
            4157.697070174007,
            1.012145340361108,
            0.20484382843529,
        ]
    )
    edges = np.array([50.17684075342481, 50.19246575342481])

    cdf, first_moment = model.cdf_and_partial_first_moment(edges)
    weight = float(np.diff(cdf)[0])
    interval_moment = float(np.diff(first_moment)[0])
    centered_moment = interval_moment - edges[0] * weight
    centered_upper = float(np.diff(edges)[0] * weight)
    lower, _ = model.support_bounds()
    quadrature = quad(
        lambda age: age * _scalar_pdf(model, age),
        lower,
        edges[1],
        epsabs=1.0e-20,
        epsrel=1.0e-12,
    )[0]

    assert weight == pytest.approx(1.2410937480236668e-08, rel=2e-8)
    assert interval_moment == pytest.approx(quadrature, rel=2e-13, abs=1e-20)
    assert 0.0 <= centered_moment <= centered_upper


def test_pem_converges_to_shifted_exponential_as_lower_screen_reaches_base() -> None:
    pem = _model("pem")
    pem.p.update({"tau_aq": 20.0, "n1": 2.0, "n_delta": 1.0e10})
    shifted = _model("exp_shifted")
    shifted.p.update({"mu": 20.0, "shift": 20.0 * np.log(2.0)})
    ages = np.array([14.0, 20.0, 40.0, 80.0, 160.0])

    assert pem.cdf(ages) == pytest.approx(shifted.cdf(ages), abs=2e-10)
    assert pem.pdf(ages) == pytest.approx(shifted.pdf(ages), abs=2e-11)
