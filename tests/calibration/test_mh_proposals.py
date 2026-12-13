# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Targeted tests for fixed Metropolis--Hastings proposals."""

from __future__ import annotations

import math
import pickle
from copy import deepcopy
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import multivariate_normal

from pyages.calibration.methods.mh import MetropolisHastings, MHConfig
from pyages.calibration.methods.mh.ig_coordinates import (
    physical_to_scipy_coordinates,
    scipy_to_physical_coordinates,
)
from pyages.calibration.methods.mh.proposals import (
    ComponentwiseRandomWalk,
    GaussianRandomWalk,
    MultiScaleGaussianRandomWalk,
    TransformedGaussianRandomWalk,
    native_to_sum_difference,
    regularize_empirical_covariance,
    sum_difference_inverse_jacobian,
    sum_difference_log_abs_det_jacobian,
    sum_difference_to_native,
)
from pyages.calibration.methods.mh.sampler import _MHState
from pyages.calibration.methods.mh.transforms import BoundedLogitTransform
from tests.calibration._mh_test_support import bind_posterior_target


class _BoundedTarget:
    p = {"mu": 10.0, "shift": 10.0}

    def set_param_from_array(self, values):
        self.p = dict(zip(self.p, values, strict=True))

    @staticmethod
    def param_within_calibration_range_array(values):
        return 0.1 <= values[0] <= 70.0 and 0.0 <= values[1] <= 70.0


def test_componentwise_proposal_uses_the_seeded_scalar_draw_protocol():
    sampler = MetropolisHastings(config=MHConfig(prior_option=False, likelihood=True))
    proposal = ComponentwiseRandomWalk("bounds", 0.1)
    proposal.names = ("mu", "shift")
    proposal.steps = np.array([1.5, 2.0])
    sampler._proposal = proposal  # noqa: SLF001
    actual_rng = np.random.default_rng(2468)
    expected_rng = np.random.default_rng(2468)
    current = [10.0, 30.0]

    actual = sampler._draw_proposal(current, actual_rng)  # noqa: SLF001
    expected = [
        current[0] + 1.5 * expected_rng.standard_normal(),
        current[1] + 2.0 * expected_rng.standard_normal(),
    ]

    assert actual == expected


def test_sum_difference_roundtrip_and_constant_jacobian():
    points = ([10.0, 30.0], [0.1, 0.0], [70.0, 70.0])
    for point in points:
        assert np.allclose(
            sum_difference_to_native(native_to_sum_difference(point)), point
        )
    jacobian = sum_difference_inverse_jacobian()
    assert abs(np.linalg.det(jacobian)) == 0.5
    assert sum_difference_log_abs_det_jacobian() == -math.log(2.0)


def test_correlated_proposal_has_requested_covariance_and_is_symmetric():
    covariance = np.array([[4.0, -1.5], [-1.5, 2.0]])
    proposal = GaussianRandomWalk(covariance)
    rng = np.random.default_rng(4381)
    current = np.array([10.0, 30.0])
    increments = np.array(
        [proposal.draw(current, rng) - current for _ in range(60_000)]
    )
    assert np.allclose(
        np.cov(increments, rowvar=False), covariance, rtol=0.035, atol=0.035
    )

    proposed = np.array([12.0, 27.0])
    forward = multivariate_normal.logpdf(proposed, mean=current, cov=covariance)
    reverse = multivariate_normal.logpdf(current, mean=proposed, cov=covariance)
    assert forward == reverse
    assert proposal.log_hastings_ratio(current, proposed) == 0.0


def test_correlated_proposal_owns_a_read_only_covariance_snapshot() -> None:
    covariance = np.array([[4.0, -1.5], [-1.5, 2.0]])
    proposal = GaussianRandomWalk(covariance)

    covariance[0, 0] = 99.0

    assert proposal.covariance[0, 0] == 4.0
    assert not proposal.covariance.flags.writeable
    with pytest.raises(ValueError, match="read-only"):
        proposal.covariance[0, 0] = 3.0
    with pytest.raises(ValueError, match="cannot set WRITEABLE flag"):
        proposal.covariance.setflags(write=True)


def test_proposal_is_reproducible_for_a_fixed_seed():
    proposal = GaussianRandomWalk.diagonal((2.0, 5.0), "sum_difference")
    first = np.random.default_rng(9012)
    second = np.random.default_rng(9012)
    draws_a = [proposal.draw((10.0, 30.0), first) for _ in range(20)]
    draws_b = [proposal.draw((10.0, 30.0), second) for _ in range(20)]
    assert np.array_equal(draws_a, draws_b)


def test_regularized_empirical_covariance_is_positive_definite():
    samples = np.column_stack((np.arange(20.0), 2.0 * np.arange(20.0)))
    covariance = regularize_empirical_covariance(samples, relative_ridge=1.0e-6)
    assert np.all(np.linalg.eigvalsh(covariance) > 0.0)


def test_zero_ridge_still_repairs_a_singular_empirical_covariance() -> None:
    samples = np.column_stack((np.arange(20.0), 2.0 * np.arange(20.0)))

    covariance = regularize_empirical_covariance(samples, relative_ridge=0.0)

    assert np.allclose(covariance, covariance.T)
    assert np.all(np.linalg.eigvalsh(covariance) > 0.0)


@pytest.mark.parametrize(
    ("covariance", "message"),
    [
        (np.ones(2), "square matrix"),
        (np.array([[1.0, np.nan], [np.nan, 1.0]]), "finite"),
        (np.array([[1.0, 0.5], [0.0, 1.0]]), "symmetric"),
        (np.array([[1.0, 2.0], [2.0, 1.0]]), "positive definite"),
    ],
)
@pytest.mark.parametrize("proposal_type", ["gaussian", "transformed", "multi_scale"])
def test_gaussian_proposals_share_strict_covariance_validation(
    covariance: np.ndarray,
    message: str,
    proposal_type: str,
) -> None:
    transform = BoundedLogitTransform(np.zeros(2), np.ones(2))

    with pytest.raises(ValueError, match=message):
        if proposal_type == "gaussian":
            GaussianRandomWalk(covariance)
        elif proposal_type == "transformed":
            TransformedGaussianRandomWalk(covariance, transform)
        else:
            MultiScaleGaussianRandomWalk(
                covariance,
                np.array([0.5, 1.0]),
                np.array([0.5, 0.5]),
            )


@pytest.mark.parametrize(
    "samples",
    [np.ones(3), np.ones((1, 2))],
)
def test_empirical_covariance_requires_multiple_multivariate_draws(
    samples: np.ndarray,
) -> None:
    with pytest.raises(ValueError, match="at least two multivariate draws"):
        regularize_empirical_covariance(samples)


@pytest.mark.parametrize("relative_ridge", [-1.0, math.inf])
def test_empirical_covariance_rejects_an_invalid_ridge(relative_ridge: float) -> None:
    with pytest.raises(ValueError, match="finite and non-negative"):
        regularize_empirical_covariance(np.eye(2), relative_ridge)


def test_gaussian_proposal_validates_coordinate_specific_dimensions() -> None:
    with pytest.raises(ValueError, match="coordinate_system"):
        GaussianRandomWalk(np.eye(2), "unknown")
    with pytest.raises(ValueError, match="2x2"):
        GaussianRandomWalk(np.eye(1), "sum_difference")
    with pytest.raises(ValueError, match="3x3"):
        GaussianRandomWalk(np.eye(2), "scipy_ig")
    with pytest.raises(ValueError, match="dimensions differ"):
        GaussianRandomWalk(np.eye(2)).draw([1.0], np.random.default_rng(1))


def test_gaussian_proposal_copy_pickle_and_scale_contracts() -> None:
    proposal = GaussianRandomWalk.diagonal([1.0, 2.0])

    assert deepcopy(proposal) is proposal
    restored = pickle.loads(pickle.dumps(proposal))
    assert restored.coordinate_system == proposal.coordinate_system
    assert np.array_equal(restored.covariance, proposal.covariance)
    assert not restored.covariance.flags.writeable
    with pytest.raises(ValueError, match="finite positive"):
        GaussianRandomWalk.diagonal([1.0, 0.0])


def test_scipy_ig_draw_and_invalid_hastings_inputs_are_explicit() -> None:
    proposal = GaussianRandomWalk(np.eye(3), "scipy_ig")
    current = np.array([2400.0, 21000.0, 34.0])

    drawn = proposal.draw(current, np.random.default_rng(41))

    assert drawn.shape == (3,)
    assert np.all(np.isfinite(drawn))
    assert proposal.log_hastings_ratio(current, [1.0, -1.0, 0.0]) == 0.0
    assert proposal.log_hastings_ratio(current, [1.0, np.nan, 0.0]) == 0.0


def test_componentwise_proposal_reports_preparation_errors_and_metadata() -> None:
    proposal = ComponentwiseRandomWalk("configured", 0.25)
    lpm = SimpleNamespace(
        get_param_names=lambda: ["first", "second"],
        configured_parameter_steps=lambda: {"first": 1.0, "extra": 2.0},
    )
    with pytest.raises(ValueError, match="missing=.*second.*extra=.*extra"):
        proposal.prepare(lpm)
    with pytest.raises(RuntimeError, match="prepare"):
        proposal.draw([1.0, 2.0], np.random.default_rng(1))

    proposal.names = ("first", "second")
    proposal.steps = np.array([1.0, 2.0])
    with pytest.raises(ValueError, match="dimensions differ"):
        proposal.draw([1.0], np.random.default_rng(1))
    metadata: dict[str, object] = {}
    proposal.add_metadata(metadata)
    assert metadata == {
        "MH_delta_source": "configured",
        "MH_delta_first": 1.0,
        "MH_delta_second": 2.0,
    }


def test_componentwise_bounds_preparation_and_metadata_are_explicit() -> None:
    proposal = ComponentwiseRandomWalk("bounds", 0.25)
    untouched: dict[str, object] = {}
    proposal.add_metadata(untouched)
    assert untouched == {}
    lpm = SimpleNamespace(
        get_param_names=lambda: ["first", "second"],
        get_calibration_range_width=lambda name: {"first": 4.0, "second": 8.0}[name],
    )

    proposal.prepare(lpm)
    metadata: dict[str, object] = {}
    proposal.add_metadata(metadata)

    assert np.array_equal(proposal.steps, [1.0, 2.0])
    assert proposal.log_hastings_ratio([1.0, 2.0], [2.0, 3.0]) == 0.0
    assert metadata == {
        "MH_delta_source": "bounds",
        "MH_delta_fraction": 0.25,
        "MH_delta_first": 1.0,
        "MH_delta_second": 2.0,
    }


@pytest.mark.parametrize("invalid_step", [0.0, -1.0, math.inf])
def test_componentwise_preparation_rejects_invalid_steps(invalid_step: float) -> None:
    proposal = ComponentwiseRandomWalk("configured", 0.25)
    lpm = SimpleNamespace(
        get_param_names=lambda: ["first"],
        configured_parameter_steps=lambda: {"first": invalid_step},
    )

    with pytest.raises(ValueError, match="finite and positive"):
        proposal.prepare(lpm)


def test_empirical_covariance_rejects_non_finite_samples() -> None:
    with pytest.raises(ValueError, match="finite values"):
        regularize_empirical_covariance(np.array([[1.0, np.nan], [2.0, 3.0]]))


@pytest.mark.parametrize(
    ("multipliers", "probabilities", "message"),
    [
        ([1.0], [1.0], "at least two"),
        ([0.0, 1.0], [0.5, 0.5], "multipliers must be finite and positive"),
        ([0.5, 1.0], [1.0], "probabilities must match"),
        ([0.5, 1.0], [0.0, 1.0], "probabilities must be finite and positive"),
        ([0.5, 1.0], [0.4, 0.5], "probabilities must sum to one"),
    ],
)
def test_multi_scale_proposal_validates_its_mixture(
    multipliers: list[float],
    probabilities: list[float],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        MultiScaleGaussianRandomWalk(
            np.eye(2),
            np.asarray(multipliers),
            np.asarray(probabilities),
        )


def test_transformed_and_multi_scale_proposals_validate_and_track_draws() -> None:
    transform = BoundedLogitTransform(np.zeros(2), np.ones(2))
    transformed = TransformedGaussianRandomWalk(np.eye(2), transform)
    multi_scale = MultiScaleGaussianRandomWalk(
        np.eye(2),
        np.array([0.5, 1.0]),
        np.array([0.5, 0.5]),
        transform,
    )
    with pytest.raises(ValueError, match="dimensions differ"):
        transformed.draw([0.5], np.random.default_rng(1))
    with pytest.raises(ValueError, match="dimensions differ"):
        multi_scale.draw([0.5], np.random.default_rng(1))

    current = np.array([0.25, 0.75])
    proposed = multi_scale.draw(current, np.random.default_rng(21))

    assert multi_scale.last_component_index in {0, 1}
    assert proposed.shape == current.shape
    assert multi_scale.log_hastings_ratio(current, proposed) == pytest.approx(
        transform.log_abs_det_forward_jacobian(current)
        - transform.log_abs_det_forward_jacobian(proposed)
    )


@pytest.mark.parametrize(
    "function", [native_to_sum_difference, sum_difference_to_native]
)
def test_sum_difference_coordinates_require_two_parameters(function) -> None:
    with pytest.raises(ValueError, match="exactly two"):
        function([1.0])


def test_scipy_ig_proposal_roundtrip_and_hastings_jacobian():
    current = np.array([2400.0, 21000.0, 34.0])
    assert scipy_to_physical_coordinates(
        physical_to_scipy_coordinates(current)
    ) == pytest.approx(current)
    proposal = GaussianRandomWalk(np.eye(3), coordinate_system="scipy_ig")
    proposed = np.array([2000.0, 16000.0, 33.5])
    assert proposal.log_hastings_ratio(current, proposed) == pytest.approx(
        math.log(proposed[1] / current[1])
    )


def test_target_and_bounds_do_not_depend_on_proposal_choice():
    componentwise = MetropolisHastings(
        config=MHConfig(prior_option=False, likelihood=True)
    )
    transformed = MetropolisHastings(
        config=MHConfig(
            prior_option=False,
            likelihood=True,
            proposal_kind="sum_difference",
            proposal_scales=(2.0, 5.0),
        )
    )
    for sampler in (componentwise, transformed):

        def predict_for_lpm(lpm, params):
            lpm.set_param_from_array(params)
            return [float(np.sqrt(params[0] ** 2 + 0.5 * params[1] ** 2))]

        problem = SimpleNamespace(
            lpm=_BoundedTarget(),
            predict_for_lpm=predict_for_lpm,
            ensure_prepared=lambda: None,
        )
        bind_posterior_target(sampler, problem)
    args = ([10.0, 30.0], np.array([1.0]), np.array([1.0]))
    componentwise_target = componentwise._log_posterior_eval(*args)  # noqa: SLF001
    transformed_target = transformed._log_posterior_eval(*args)  # noqa: SLF001
    assert transformed_target == componentwise_target

    transformed._proposal = GaussianRandomWalk.diagonal((100.0, 100.0))
    rng = np.random.default_rng(772)
    state = _MHState([10.0, 30.0], *transformed_target)
    for _ in range(500):
        state, _ = transformed._mcmc_step(  # noqa: SLF001
            state,
            np.array([1.0]),
            np.array([1.0]),
            rng,
        )
        assert _BoundedTarget.param_within_calibration_range_array(state.params)
