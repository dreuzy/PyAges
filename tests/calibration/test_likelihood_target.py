# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for likelihoods and sampler-independent posterior targets."""

from __future__ import annotations

import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from pyages.calibration.likelihood import (
    GaussianIndependent,
    LikelihoodSpec,
)
from pyages.calibration.methods.mh import MetropolisHastings, MHConfig
from pyages.calibration.methods.mh.proposals import GaussianRandomWalk
from pyages.calibration.methods.mh.runner import MetropolisHastingsRunner
from pyages.calibration.methods.mh.sampler import _MHState
from pyages.calibration.objective import ObjectiveSpec
from pyages.calibration.posterior import PosteriorTarget
from tests.calibration._mh_test_support import bind_posterior_target


class _FakeLpm:
    def __init__(self) -> None:
        self.p = {"x": 3.0}

    @staticmethod
    def param_within_calibration_range_array(values) -> bool:
        return len(values) == 1 and 0.0 <= values[0] <= 10.0

    def set_param_from_array(self, values) -> None:
        self.p["x"] = float(values[0])

    def get_parameters_to_array(self) -> list[float]:
        return list(self.p.values())


class _FakeProblem:
    def __init__(self) -> None:
        self.lpm = _FakeLpm()
        self.prediction_calls = 0

    @staticmethod
    def ensure_prepared() -> None:
        return None

    @staticmethod
    def prepared_observation_arrays() -> tuple[np.ndarray, np.ndarray]:
        return np.array([1.0, 4.0]), np.array([0.5, 2.0])

    def predict_for_lpm(self, lpm, params) -> list[float]:
        self.prediction_calls += 1
        lpm.set_param_from_array(params)
        return [float(params[0]), 2.0 * float(params[0])]


class _QuadraticPrior:
    option = True

    @staticmethod
    def log_evaluate(_lpm, params: list[float]) -> float:
        return -0.25 * params[0] ** 2


class _ZeroSupportPrior:
    option = True

    @staticmethod
    def log_evaluate(_lpm, _params: list[float]) -> float:
        return -math.inf


def test_gaussian_independent_exposes_total_and_observation_contributions() -> None:
    likelihood = GaussianIndependent()
    evaluation = likelihood.evaluate_log_likelihood(
        [1.0, 4.0],
        [3.0, 6.0],
        [0.5, 2.0],
    )
    expected_target_contributions = (-8.0, -0.5)
    expected_normalization = (
        -math.log(0.5) - 0.5 * math.log(2.0 * math.pi),
        -math.log(2.0) - 0.5 * math.log(2.0 * math.pi),
    )

    assert isinstance(likelihood, LikelihoodSpec)
    assert evaluation.deviance == 17.0
    assert evaluation.log_target == -8.5
    assert evaluation.log_target_contributions == expected_target_contributions
    assert evaluation.log_likelihood_contributions == pytest.approx(
        tuple(
            target + normalization
            for target, normalization in zip(
                expected_target_contributions,
                expected_normalization,
                strict=True,
            )
        )
    )
    assert evaluation.log_likelihood == pytest.approx(
        sum(evaluation.log_likelihood_contributions)
    )


def test_gaussian_independent_validates_errors_and_broadcasts_a_scalar() -> None:
    likelihood = GaussianIndependent()
    evaluation = likelihood.evaluate_log_likelihood([1.0, 2.0], [2.0, 4.0], 0.5)

    assert evaluation.deviance == 20.0
    with pytest.raises(ValueError, match="same shape"):
        likelihood.evaluate_log_likelihood([1.0], [1.0, 2.0], [1.0])
    with pytest.raises(ValueError, match="strictly positive"):
        likelihood.evaluate_log_likelihood([1.0], [1.0], [0.0])
    with pytest.raises(ValueError, match="finite"):
        likelihood.evaluate_log_likelihood([1.0], [np.nan], [1.0])


def test_prepared_gaussian_likelihood_is_exactly_equivalent() -> None:
    likelihood = GaussianIndependent()
    observed = np.array([1.0, 4.0, 8.0])
    errors = np.array([0.5, 2.0, 0.25])
    modeled = np.array([3.0, 6.0, 7.5])

    ordinary = likelihood.evaluate_log_likelihood(observed, modeled, errors)
    prepared = likelihood.prepare(observed, errors)(modeled)

    assert prepared == ordinary


def test_likelihood_provenance_is_json_serializable_and_explicit() -> None:
    provenance = GaussianIndependent().to_dict()

    assert provenance["name"] == "gaussian_independent"
    assert provenance["parameters"] == {
        "mean": "forward_model_prediction",
        "standard_deviation": "prepared_observation_error",
    }
    assert provenance["target_normalization"] == (
        "omit_parameter_independent_constants"
    )
    assert json.loads(json.dumps(provenance)) == provenance


def test_posterior_target_composes_likelihood_prior_and_calibration_ranges() -> None:
    problem = _FakeProblem()
    target = PosteriorTarget(problem, prior=_QuadraticPrior())

    evaluation = target.evaluate([3.0])

    assert evaluation.within_calibration_ranges is True
    assert evaluation.likelihood is not None
    assert evaluation.likelihood.deviance == 17.0
    assert evaluation.log_prior == -2.25
    assert evaluation.log_posterior == -10.75
    assert evaluation.concentrations == (3.0, 6.0)
    assert len(evaluation.log_likelihood_contributions or ()) == 2


def test_posterior_target_rejects_ranges_before_forward_or_prior_evaluation() -> None:
    problem = _FakeProblem()
    target = PosteriorTarget(problem, prior=_QuadraticPrior())
    initial_candidate = target.candidate_lpm.get_parameters_to_array()

    evaluation = target.evaluate([11.0])

    assert evaluation.log_posterior == -math.inf
    assert evaluation.within_calibration_ranges is False
    assert evaluation.concentrations == ()
    assert problem.prediction_calls == 0
    assert target.candidate_lpm.get_parameters_to_array() == initial_candidate


def test_posterior_target_preserves_exact_zero_prior_support() -> None:
    target = PosteriorTarget(_FakeProblem(), prior=_ZeroSupportPrior())

    evaluation = target.evaluate([3.0])

    assert evaluation.within_calibration_ranges is True
    assert evaluation.log_prior == -math.inf
    assert evaluation.log_posterior == -math.inf


def test_objective_spec_is_not_accepted_as_a_likelihood() -> None:
    with pytest.raises(TypeError, match="LikelihoodSpec"):
        PosteriorTarget(
            _FakeProblem(),
            likelihood=ObjectiveSpec.pyages_default(),
        )
    with pytest.raises(TypeError, match="LikelihoodSpec"):
        MetropolisHastings(
            MHConfig(),
            likelihood_spec=ObjectiveSpec.pyages_default(),
        )


def test_mh_sampler_preserves_the_historical_numeric_target_and_tuple() -> None:
    problem = _FakeProblem()
    sampler = MetropolisHastings(MHConfig(prior_option=True, likelihood=True))
    bind_posterior_target(sampler, problem, prior=_QuadraticPrior())

    log_target, chi_square, concentrations = sampler._log_posterior_eval(  # noqa: SLF001
        [3.0],
        np.array([1.0, 4.0]),
        np.array([0.5, 2.0]),
    )

    assert log_target == -10.75
    assert chi_square == 17.0
    assert concentrations == [3.0, 6.0]
    assert isinstance(sampler._target, PosteriorTarget)  # noqa: SLF001


def test_mh_rejects_an_out_of_range_proposal_without_committing_it(
    monkeypatch,
) -> None:
    problem = _FakeProblem()
    sampler = MetropolisHastings(MHConfig(prior_option=False, likelihood=True))
    bind_posterior_target(sampler, problem)
    sampler._proposal = SimpleNamespace(  # noqa: SLF001
        log_hastings_ratio=lambda _current, _proposed: 0.0
    )
    observed, errors = problem.prepared_observation_arrays()
    initial = [3.0]
    log_posterior, chi_square, concentrations = sampler._log_posterior_eval(  # noqa: SLF001
        initial,
        observed,
        errors,
    )
    monkeypatch.setattr(sampler, "_draw_proposal", lambda *_args: [11.0])

    state, accepted = sampler._mcmc_step(  # noqa: SLF001
        _MHState(initial, log_posterior, chi_square, concentrations),
        observed,
        errors,
        np.random.default_rng(42),
    )

    assert accepted is False
    assert state.params == initial
    assert problem.lpm.get_parameters_to_array() == initial
    assert sampler._target.candidate_lpm.get_parameters_to_array() == initial  # noqa: SLF001


def test_seeded_mh_transitions_are_unchanged_by_target_refactoring() -> None:
    problem = _FakeProblem()
    sampler = MetropolisHastings(
        MHConfig(
            nsteps=8,
            burn_in=0.0,
            thinning=1,
            prior_option=False,
            likelihood=True,
            seed=20261128,
        )
    )
    bind_posterior_target(sampler, problem)
    sampler._proposal = GaussianRandomWalk.diagonal((0.75,))  # noqa: SLF001
    observed, errors = problem.prepared_observation_arrays()
    log_posterior, chi_square, concentrations = sampler._log_posterior_eval(  # noqa: SLF001
        [3.0],
        observed,
        errors,
    )
    state = _MHState([3.0], log_posterior, chi_square, concentrations)
    rng = np.random.default_rng(20261128)
    accepted: list[bool] = []
    states: list[float] = []
    for _ in range(8):
        state, success = sampler._mcmc_step(  # noqa: SLF001
            state,
            observed,
            errors,
            rng,
        )
        accepted.append(success)
        states.append(state.params[0])

    assert accepted == [False, True, False, False, True, True, False, False]
    np.testing.assert_array_equal(
        states,
        [
            3.0,
            2.593883912596301,
            2.593883912596301,
            2.593883912596301,
            2.5019717828650534,
            1.7417895751093206,
            1.7417895751093206,
            1.7417895751093206,
        ],
    )
    assert state.log_posterior == -1.1338398592428454
    assert state.chi_square == 2.2676797184856907


def test_mh_parameter_provenance_includes_serialized_likelihood() -> None:
    sampler = MetropolisHastings(MHConfig(prior_option=False, likelihood=True))

    payload = sampler.configuration_metadata()

    assert payload["likelihood_name"] == "gaussian_independent"
    assert json.loads(payload["likelihood_provenance"]) == (
        GaussianIndependent().to_dict()
    )

    managed_metadata = MetropolisHastingsRunner._resolved_metadata(  # noqa: SLF001
        None,
        {},
        {},
        {},
    )
    assert managed_metadata["likelihood_name"] == "gaussian_independent"
    assert json.loads(managed_metadata["likelihood_provenance"]) == (
        GaussianIndependent().to_dict()
    )
