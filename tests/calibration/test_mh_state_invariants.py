# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Regression tests for committed and candidate MH state separation."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pytest

from pyages.calibration.methods.mh import (
    MetropolisHastings,
    MHConfig,
    MHProposalEvaluationError,
)
from pyages.calibration.methods.mh.sampler import _MHState
from pyages.calibration.problem import CalibrationProblem
from pyages.convolution import ConvolutionError, ConvolutionTracers
from pyages.lpm import build_lpm
from tests.calibration._mh_test_support import bind_posterior_target


class _RejectRng:
    @staticmethod
    def random() -> float:
        return 1.0


def _problem() -> CalibrationProblem:
    model = build_lpm("exp")
    tracers = ConvolutionTracers(names=["cfc11"], date=2010.0)
    observations = tracers.convolve(model, return_type="concentrations")
    observations.set_relative_errors(0.01)
    return CalibrationProblem(
        observations,
        "exp",
        explore_objective=False,
        explore_reachable=False,
    ).prepare()


def _prepared_sampler(problem: CalibrationProblem, config: MHConfig):
    sampler = MetropolisHastings(config)
    bind_posterior_target(sampler, problem)
    sampler.prior.load(problem.lpm)
    sampler._proposal = SimpleNamespace(  # noqa: SLF001
        log_hastings_ratio=lambda _current, _candidate: 0.0
    )
    return sampler


def test_rejected_candidate_never_changes_committed_lpm(monkeypatch) -> None:
    problem = _problem()
    sampler = _prepared_sampler(
        problem,
        MHConfig(prior_option=False, likelihood=True),
    )
    observed, errors = problem.prepared_observation_arrays()
    current = problem.lpm.get_parameters_to_array()
    log_p, chi_square, concentrations = sampler._log_posterior_eval(  # noqa: SLF001
        current,
        observed,
        errors,
    )
    monkeypatch.setattr(sampler, "_draw_proposal", lambda *_args: [90.0])

    selected = sampler._mcmc_step(  # noqa: SLF001
        _MHState(current, log_p, chi_square, concentrations),
        observed,
        errors,
        _RejectRng(),
    )

    state, accepted = selected
    assert accepted is False
    assert state.params == current
    assert problem.lpm.get_parameters_to_array() == current
    assert sampler._target.candidate_lpm.get_parameters_to_array() == [90.0]  # noqa: SLF001


def test_prior_only_accepted_candidate_is_committed(monkeypatch) -> None:
    problem = _problem()
    sampler = _prepared_sampler(
        problem,
        MHConfig(prior_option=False, likelihood=False),
    )
    observed, errors = problem.prepared_observation_arrays()
    current = problem.lpm.get_parameters_to_array()
    monkeypatch.setattr(sampler, "_draw_proposal", lambda *_args: [20.0])

    selected = sampler._mcmc_step(  # noqa: SLF001
        _MHState(current, 0.0, 0.0, [np.nan]),
        observed,
        errors,
        np.random.default_rng(123),
    )

    state, accepted = selected
    assert accepted is True
    assert state.params == [20.0]
    assert problem.lpm.get_parameters_to_array() == [20.0]


def test_candidate_convolution_error_can_be_audited_and_rejected(monkeypatch) -> None:
    problem = _problem()
    sampler = _prepared_sampler(
        problem,
        MHConfig(
            prior_option=False,
            likelihood=True,
            max_convolution_error_rejections=2,
        ),
    )
    observed, errors = problem.prepared_observation_arrays()
    current = _MHState(
        problem.lpm.get_parameters_to_array(),
        -1.0,
        2.0,
        observed.tolist(),
    )
    monkeypatch.setattr(sampler, "_draw_proposal", lambda *_args: [90.0])
    monkeypatch.setattr(
        sampler,
        "_log_posterior_eval",
        lambda *_args: (_ for _ in ()).throw(ConvolutionError("round-off")),
    )

    state, accepted = sampler._mcmc_step(  # noqa: SLF001
        current,
        observed,
        errors,
        np.random.default_rng(123),
    )

    assert accepted is False
    assert state is current
    assert sampler.convolution_error_rejections == 1
    assert sampler.result_metadata()["convolution_error_rejections"] == 1
    assert problem.lpm.get_parameters_to_array() == current.params


def test_candidate_convolution_error_budget_still_fails_systemic_errors(
    monkeypatch,
) -> None:
    problem = _problem()
    sampler = _prepared_sampler(
        problem,
        MHConfig(
            prior_option=False,
            likelihood=True,
            max_convolution_error_rejections=1,
        ),
    )
    observed, errors = problem.prepared_observation_arrays()
    current = _MHState(
        problem.lpm.get_parameters_to_array(),
        -1.0,
        2.0,
        observed.tolist(),
    )
    monkeypatch.setattr(sampler, "_draw_proposal", lambda *_args: [90.0])
    monkeypatch.setattr(
        sampler,
        "_log_posterior_eval",
        lambda *_args: (_ for _ in ()).throw(ConvolutionError("systemic")),
    )

    sampler._mcmc_step(  # noqa: SLF001
        current,
        observed,
        errors,
        np.random.default_rng(123),
    )
    with pytest.raises(MHProposalEvaluationError, match="budget exceeded"):
        sampler._mcmc_step(  # noqa: SLF001
            current,
            observed,
            errors,
            np.random.default_rng(124),
        )

    assert sampler.convolution_error_rejections == 1


def test_candidate_convolution_errors_remain_strict_by_default(monkeypatch) -> None:
    problem = _problem()
    sampler = _prepared_sampler(
        problem,
        MHConfig(prior_option=False, likelihood=True),
    )
    observed, errors = problem.prepared_observation_arrays()
    current = _MHState(
        problem.lpm.get_parameters_to_array(),
        -1.0,
        2.0,
        observed.tolist(),
    )
    monkeypatch.setattr(sampler, "_draw_proposal", lambda *_args: [90.0])
    monkeypatch.setattr(
        sampler,
        "_log_posterior_eval",
        lambda *_args: (_ for _ in ()).throw(ConvolutionError("strict")),
    )

    with pytest.raises(ConvolutionError, match="strict"):
        sampler._mcmc_step(  # noqa: SLF001
            current,
            observed,
            errors,
            np.random.default_rng(123),
        )


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"likelihood": "false"}, "likelihood must be a boolean"),
        ({"prior_option": 1}, "prior_option must be a boolean"),
        ({"derive_moments": 1}, "derive_moments must be a boolean"),
        ({"componentwise_fraction": True}, "componentwise_fraction"),
        ({"seed": -1}, "non-negative integer"),
        (
            {"max_convolution_error_rejections": True},
            "max_convolution_error_rejections",
        ),
        (
            {"max_convolution_error_rejections": -1},
            "max_convolution_error_rejections",
        ),
    ],
)
def test_mh_config_rejects_ambiguous_controls(kwargs, message) -> None:
    with pytest.raises((TypeError, ValueError), match=message):
        MHConfig(**kwargs)


def test_pilot_can_skip_moments_without_changing_retained_chain() -> None:
    common = {
        "nsteps": 12,
        "burn_in": 0.0,
        "thinning": 1,
        "prior_option": False,
        "likelihood": True,
        "seed": 20261202,
    }
    with_moments = MetropolisHastings(MHConfig(**common)).run(_problem())
    pilot = MetropolisHastings(MHConfig(**common, derive_moments=False))
    without_moments = pilot.run(_problem())
    moment_names = with_moments.lpm_template.moments_name()

    assert not set(moment_names).intersection(without_moments.frame.columns)
    assert with_moments.frame.drop(columns=moment_names).equals(without_moments.frame)
    assert pilot.configuration_metadata()["derive_moments"] is False
