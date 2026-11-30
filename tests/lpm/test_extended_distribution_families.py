# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Scientific identities for the four extended continuous LPM families."""

from __future__ import annotations

import numpy as np
import pytest
from scipy.integrate import quad

from pyages.lpm import build_lpm
from tests.utils import paths as test_paths


def _model(name: str):
    return build_lpm(name, directory_lpm=str(test_paths.lpm_data_dir()))


def test_bounded_beta_contains_the_uniform_family() -> None:
    beta = _model("beta_bounded")
    beta.p.update({"alpha": 1.0, "beta": 1.0, "tmin": 5.0, "delta": 30.0})
    uniform = _model("uniform")
    uniform.p.update({"tmin": 5.0, "delta": 30.0})
    ages = np.linspace(0.0, 40.0, 101)

    assert beta.pdf(ages) == pytest.approx(uniform.pdf(ages))
    assert beta.cdf(ages) == pytest.approx(uniform.cdf(ages))
    assert beta.mean() == pytest.approx(uniform.mean())
    assert beta.std() == pytest.approx(uniform.std())


def test_generalized_gamma_contains_gamma_and_weibull() -> None:
    generalized = _model("generalized_gamma")
    gamma = _model("gamma")
    weibull = _model("weibull")
    ages = np.linspace(0.1, 80.0, 151)

    generalized.p.update({"alpha": 2.4, "power": 1.0, "scale": 7.0})
    gamma.p.update({"k": 2.4, "scale": 7.0})
    assert generalized.pdf(ages) == pytest.approx(gamma.pdf(ages), rel=2e-13)
    assert generalized.cdf(ages) == pytest.approx(gamma.cdf(ages), rel=2e-13)
    assert generalized.mean() == pytest.approx(gamma.mean(), rel=2e-13)

    generalized.p.update({"alpha": 1.0, "power": 1.7, "scale": 12.0})
    weibull.p.update({"k": 1.7, "lambda": 12.0})
    assert generalized.pdf(ages) == pytest.approx(weibull.pdf(ages), rel=2e-13)
    assert generalized.cdf(ages) == pytest.approx(weibull.cdf(ages), rel=2e-13)
    assert generalized.mean() == pytest.approx(weibull.mean(), rel=2e-13)


def test_truncated_lomax_is_normalized_and_has_consistent_quantiles() -> None:
    model = _model("lomax_truncated")
    model.p.update({"shape": 0.7, "scale": 15.0, "max_age": 350.0})
    mass = quad(lambda age: float(model.pdf(age)), 0.0, 350.0, epsabs=1e-12)[0]
    probabilities = np.array([0.0, 0.1, 0.5, 0.9, 1.0])
    quantiles = model.cdf_inv(probabilities)

    assert mass == pytest.approx(1.0, rel=2e-13)
    assert quantiles[0] == 0.0
    assert quantiles[-1] == 350.0
    assert model.cdf(quantiles) == pytest.approx(probabilities, abs=2e-14)
    assert model.pdf(350.1) == 0.0


def test_smooth_shapefree_defaults_to_equal_weights_and_a_uniform_density() -> None:
    model = _model("shapefree_smooth")
    model.set_param_from_array(model.param_init())
    state = model.fixed_scientific_state()
    support = float(state["support_max"])
    ages = np.linspace(1.0, support - 1.0, 101)

    assert state == {"basis": "bernstein", "support_max": 200.0, "components": 4}
    assert model.weights() == pytest.approx(np.full(4, 0.25), abs=2e-15)
    assert model.pdf(ages) == pytest.approx(np.full(ages.shape, 1.0 / support))
    assert model.cdf_inv(model.cdf(ages)) == pytest.approx(ages, abs=2e-10)
    assert model.mean() == pytest.approx(support / 2.0)
    assert model.std() == pytest.approx(support / np.sqrt(12.0))
