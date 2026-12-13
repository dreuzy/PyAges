# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for bounded transforms and local multi-scale MH proposals."""

from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import multivariate_normal

from pyages.calibration.methods.mh import MetropolisHastings, MHConfig
from pyages.calibration.methods.mh.proposals import (
    MultiScaleGaussianRandomWalk,
    TransformedGaussianRandomWalk,
)
from pyages.calibration.methods.mh.sampler import _MHState
from pyages.calibration.methods.mh.transforms import (
    BoundedLogitTransform,
    TransformCoordinateError,
)


def _transform() -> BoundedLogitTransform:
    return BoundedLogitTransform(
        lower=np.array([0.0, -5.0]),
        upper=np.array([10.0, 15.0]),
        names=("first", "second"),
    )


def test_bounded_logit_roundtrip_and_open_support() -> None:
    transform = _transform()
    physical = np.array([2.5, 7.0])

    assert transform.inverse(transform.forward(physical)) == pytest.approx(physical)
    assert np.all(transform.inverse(np.array([-30.0, 30.0])) > transform.lower)
    assert np.all(transform.inverse(np.array([-30.0, 30.0])) < transform.upper)
    nearest = np.array(
        [
            np.nextafter(transform.lower[0], transform.upper[0]),
            np.nextafter(transform.upper[1], transform.lower[1]),
        ]
    )
    assert np.all(np.isfinite(transform.forward(nearest)))
    with pytest.raises(TransformCoordinateError, match="representable"):
        transform.inverse(np.array([-1.0e3, 1.0e3]))
    with pytest.raises(ValueError, match="strictly inside"):
        transform.forward([0.0, 7.0])
    with pytest.raises(ValueError, match="strictly inside"):
        transform.log_abs_det_forward_jacobian([2.5, 15.0])


def test_bounded_logit_analytic_jacobian_matches_finite_differences() -> None:
    transform = _transform()
    physical = np.array([2.5, 7.0])
    step = 1.0e-6
    numerical = np.empty((2, 2), dtype=float)
    for column in range(2):
        plus = physical.copy()
        minus = physical.copy()
        plus[column] += step
        minus[column] -= step
        numerical[:, column] = (transform.forward(plus) - transform.forward(minus)) / (
            2.0 * step
        )

    expected = math.log(abs(float(np.linalg.det(numerical))))
    assert transform.log_abs_det_forward_jacobian(physical) == pytest.approx(
        expected, rel=1.0e-9
    )


def test_transformed_gaussian_has_exact_hastings_correction() -> None:
    transform = _transform()
    covariance = np.array([[0.7, -0.2], [-0.2, 0.4]])
    proposal = TransformedGaussianRandomWalk(covariance, transform)
    current = np.array([2.5, 7.0])
    proposed = np.array([8.0, -1.0])
    current_z = transform.forward(current)
    proposed_z = transform.forward(proposed)

    log_forward = multivariate_normal.logpdf(
        proposed_z, mean=current_z, cov=covariance
    ) + transform.log_abs_det_forward_jacobian(proposed)
    log_reverse = multivariate_normal.logpdf(
        current_z, mean=proposed_z, cov=covariance
    ) + transform.log_abs_det_forward_jacobian(current)

    assert proposal.log_hastings_ratio(current, proposed) == pytest.approx(
        log_reverse - log_forward
    )


def test_multi_scale_proposal_is_reproducible_and_has_expected_variance() -> None:
    covariance = np.array([[2.0, 0.4], [0.4, 1.0]])
    factors = np.array([0.25, 1.0, 3.0])
    weights = np.array([0.2, 0.7, 0.1])
    proposal = MultiScaleGaussianRandomWalk(covariance, factors, weights)
    first = np.random.default_rng(815)
    current = np.array([0.0, 0.0])

    draws_a = np.array([proposal.draw(current, first) for _ in range(15_000)])
    mixture_variance = float(np.sum(weights * factors**2))
    reproducible_a = np.random.default_rng(912)
    reproducible_b = np.random.default_rng(912)

    assert np.array_equal(
        [proposal.draw(current, reproducible_a) for _ in range(50)],
        [proposal.draw(current, reproducible_b) for _ in range(50)],
    )
    assert np.cov(draws_a, rowvar=False) == pytest.approx(
        covariance * mixture_variance, rel=0.08, abs=0.08
    )
    assert proposal.log_hastings_ratio(current, draws_a[0]) == 0.0


def test_multi_scale_configuration_is_explicit_and_strict() -> None:
    config = MHConfig(
        proposal_kind="multi_scale_correlated",
        proposal_covariance=((1.0, 0.0), (0.0, 1.0)),
        step_size_multipliers=(0.25, 1.0, 3.0),
        step_size_probabilities=(0.2, 0.7, 0.1),
        proposal_coordinates="bounded_logit",
    )

    assert config.step_size_multipliers == (0.25, 1.0, 3.0)
    assert config.step_size_probabilities == (0.2, 0.7, 0.1)
    with pytest.raises(ValueError, match="sum to one"):
        MHConfig(
            proposal_kind="multi_scale_correlated",
            proposal_covariance=((1.0,),),
            step_size_multipliers=(0.5, 1.0),
            step_size_probabilities=(0.2, 0.7),
        )
    with pytest.raises(ValueError, match="configured together"):
        MHConfig(
            proposal_kind="multi_scale_correlated",
            proposal_covariance=((1.0,),),
            step_size_multipliers=(0.5, 1.0),
        )
    with pytest.raises(ValueError, match="supported only"):
        MHConfig(proposal_coordinates="bounded_logit")
    with pytest.raises(ValueError, match="only by multi_scale_correlated"):
        MHConfig(
            proposal_kind="diagonal",
            proposal_scales=(1.0,),
            step_size_multipliers=(0.5, 1.0),
            step_size_probabilities=(0.5, 0.5),
        )


def test_unrepresentable_transformed_draw_is_an_explicit_mh_rejection(
    monkeypatch,
) -> None:
    sampler = MetropolisHastings(MHConfig())
    sampler._proposal = TransformedGaussianRandomWalk(  # noqa: SLF001
        np.array([[1.0]]),
        BoundedLogitTransform(np.array([0.0]), np.array([1.0])),
    )

    def unrepresentable(*_args) -> list[float]:
        raise TransformCoordinateError("outside floating-point support")

    monkeypatch.setattr(sampler, "_draw_proposal", unrepresentable)
    monkeypatch.setattr(
        sampler,
        "_log_posterior_eval",
        lambda *_args: pytest.fail("an unrepresentable proposal must not be evaluated"),
    )
    current = _MHState([0.5], 0.0, 0.0, [0.5])

    selected, accepted = sampler._mcmc_step(  # noqa: SLF001
        current,
        np.array([0.0]),
        np.array([1.0]),
        np.random.default_rng(42),
    )

    assert selected is current
    assert accepted is False
    assert sampler.proposal_statistics == {"transform_coordinate_rejections": 1}


def test_logit_hastings_correction_recovers_a_uniform_physical_target(
    monkeypatch,
) -> None:
    """A deterministic chain-level check catches a missing Jacobian correction."""

    class _UnitIntervalLpm:
        p = {"x": 0.5}

        def set_param_from_array(self, values) -> None:
            self.p["x"] = float(values[0])

    lpm = _UnitIntervalLpm()
    problem = SimpleNamespace(lpm=lpm, ensure_prepared=lambda: None)
    sampler = MetropolisHastings(MHConfig())
    sampler._binding.bind(problem)  # noqa: SLF001
    sampler._proposal = TransformedGaussianRandomWalk(  # noqa: SLF001
        np.array([[1.0]]),
        BoundedLogitTransform(np.array([0.0]), np.array([1.0])),
    )
    monkeypatch.setattr(
        sampler,
        "_log_posterior_eval",
        lambda params, *_args: (0.0, 0.0, [float(params[0])]),
    )
    rng = np.random.default_rng(20261206)
    state = _MHState([0.5], 0.0, 0.0, [0.5])
    draws: list[float] = []
    for iteration in range(20_000):
        state, _ = sampler._mcmc_step(  # noqa: SLF001
            state,
            np.array([0.0]),
            np.array([1.0]),
            rng,
        )
        if iteration >= 2_000:
            draws.append(state.params[0])

    values = np.asarray(draws)
    assert float(np.mean(values)) == pytest.approx(0.5, abs=0.02)
    assert float(np.var(values)) == pytest.approx(1.0 / 12.0, abs=0.01)


def test_transformed_sampler_rejects_an_exact_boundary_start() -> None:
    sampler = MetropolisHastings(
        MHConfig(
            proposal_kind="correlated",
            proposal_covariance=((1.0,),),
            proposal_coordinates="bounded_logit",
        )
    )
    sampler._proposal = TransformedGaussianRandomWalk(  # noqa: SLF001
        np.array([[1.0]]),
        BoundedLogitTransform(np.array([0.0]), np.array([1.0])),
    )
    sampler._lpm_parameter_names = lambda: ["x"]  # type: ignore[method-assign]  # noqa: SLF001

    with pytest.raises(ValueError, match="strictly interior initial parameters"):
        sampler._validate_initial_proposal_coordinates([0.0])  # noqa: SLF001
