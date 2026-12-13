# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Public deterministic inversion contracts."""

from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pytest

from pyages.calibration import CalibrationProblem, ObjectiveSpec, invert_lpm
from pyages.concentrations import Concentrations
from pyages.convolution import ConvolutionError, ConvolutionTracers
from pyages.lpm import build_lpm


def _synthetic_problem(mu: float = 25.0) -> CalibrationProblem:
    target = build_lpm("exp")
    target.set_param_from_array([mu])
    tracers = ConvolutionTracers(
        names=["cfc11", "cfc12"],
        date=[2010.0, 2010.0],
    )
    generated = tracers.convolve(target, return_type="concentrations")
    generated.set_relative_errors(0.05)
    observations = Concentrations.from_dataframe(generated.frame)
    return CalibrationProblem(
        observations,
        "exp",
        explore_objective=False,
        explore_reachable=False,
    ).prepare()


def test_default_inversion_preserves_problem_and_reports_cross_metrics() -> None:
    problem = _synthetic_problem()
    committed = problem.lpm.get_parameters_to_array()

    result = invert_lpm(problem)

    assert result.success
    assert result.objective == ObjectiveSpec.pyages_default()
    assert result.objective.name == "uncertainty_l2"
    assert result.parameters["mu"] == pytest.approx(25.0, rel=2e-4)
    assert result.objective_value == pytest.approx(result.metrics["chi_square"])
    assert result.objective_name == "uncertainty_l2"
    assert result.chi_square == pytest.approx(result.objective_value)
    assert result.normalized_residual_rms == pytest.approx(
        np.sqrt(result.chi_square / len(result.residuals))
    )
    assert result.metrics["relative_l1"] >= 0.0
    assert len(result.residuals) == 2
    assert all(record.observation_key for record in result.residuals)
    assert result.target_sha256 == problem.target_signature().sha256
    assert problem.lpm.get_parameters_to_array() == committed


def test_relative_l1_and_l2_use_the_same_forward_target() -> None:
    problem = _synthetic_problem()
    starts = [{"mu": 8.0}, {"mu": 60.0}]

    l1 = invert_lpm(
        problem,
        objective=ObjectiveSpec.relative_l1(),
        starts=starts,
    )
    l2 = invert_lpm(
        problem,
        objective=ObjectiveSpec.relative_l2(),
        starts=starts,
    )

    assert l1.success and l2.success
    assert l1.target_sha256 == l2.target_sha256
    assert l1.optimizer == l2.optimizer == "powell"
    assert [dict(attempt.initial_parameters) for attempt in l1.attempts] == [
        dict(attempt.initial_parameters) for attempt in l2.attempts
    ]
    assert l1.parameters["mu"] == pytest.approx(25.0, rel=2e-4)
    assert l2.parameters["mu"] == pytest.approx(25.0, rel=2e-4)
    assert l1.objective_value == pytest.approx(l1.metrics["relative_l1"])
    assert l2.objective_value == pytest.approx(l2.metrics["relative_l2_squared"])


def test_result_residuals_recompute_from_selected_solution() -> None:
    problem = _synthetic_problem(mu=32.0)
    result = invert_lpm(
        problem,
        objective=ObjectiveSpec(loss="l1", scale="uncertainty"),
        starts=[[12.0]],
    )

    observed, errors = problem.prepared_observation_arrays()
    modeled = np.asarray([record.modeled for record in result.residuals])
    expected = modeled - observed
    np.testing.assert_allclose(
        [record.residual for record in result.residuals], expected
    )
    np.testing.assert_allclose(
        [record.standardized_residual for record in result.residuals],
        expected / errors,
    )


def test_result_has_detached_strict_json_representation() -> None:
    result = invert_lpm(_synthetic_problem(), starts=[{"mu": 12.0}])

    payload = result.to_dict()
    encoded = json.dumps(payload, allow_nan=False)

    assert '"name": "uncertainty_l2"' in encoded
    assert payload["objective_name"] == "uncertainty_l2"
    assert payload["loss"] == "l2"
    assert payload["scale"] == "uncertainty"
    assert payload["chi_square"] == pytest.approx(payload["objective_value"])
    assert payload["obj_function"] == pytest.approx(payload["normalized_residual_rms"])
    assert payload["parameters"] == {"mu": pytest.approx(25.0, rel=2e-4)}
    assert payload["attempts"][0]["initial_parameters"] == {"mu": 12.0}
    payload["parameters"]["mu"] = -1.0
    assert result.parameters["mu"] == pytest.approx(25.0, rel=2e-4)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"optimizer": "unknown"}, "optimizer"),
        ({"starts": []}, "at least one"),
        ({"starts": [[1.0, 2.0]]}, "Expected 1"),
        ({"starts": [{"wrong": 1.0}]}, "exactly match"),
        ({"starts": [[-1.0]]}, "calibration range"),
        ({"starts": [["not-a-number"]]}, "numeric"),
        ({"starts": [[np.inf]]}, "finite"),
        ({"objective": "relative_l1"}, "ObjectiveSpec"),
    ],
)
def test_inversion_rejects_invalid_controls(kwargs, message) -> None:
    problem = _synthetic_problem()

    with pytest.raises((TypeError, ValueError), match=message):
        invert_lpm(problem, **kwargs)


def test_inversion_requires_a_prepared_problem() -> None:
    prepared = _synthetic_problem()
    unprepared = CalibrationProblem(
        Concentrations.from_dataframe(prepared.observations.frame),
        "exp",
        explore_objective=False,
        explore_reachable=False,
    )

    with pytest.raises(RuntimeError, match="initialize"):
        invert_lpm(unprepared)


def test_finite_failed_optimizer_result_remains_auditable(monkeypatch) -> None:
    problem = _synthetic_problem()

    def fail_with_finite_candidate(*args, **kwargs):
        return SimpleNamespace(
            x=np.asarray([25.0]),
            success=False,
            status=2,
            message="iteration limit",
            nit=4,
            nfev=8,
        )

    monkeypatch.setattr(
        "pyages.calibration.inversion.minimize", fail_with_finite_candidate
    )
    result = invert_lpm(problem)

    assert not result.success
    assert result.parameters["mu"] == pytest.approx(25.0)
    assert result.attempts[0].parameters is not None
    assert result.attempts[0].status == 2
    assert result.attempts[0].message == "iteration limit"


def test_repeated_optimizer_candidate_reuses_exact_objective(monkeypatch) -> None:
    problem = _synthetic_problem()
    original_predict = problem.predict_for_lpm
    prediction_calls = 0

    def slightly_drifting_prediction(lpm, parameters):
        nonlocal prediction_calls
        prediction_calls += 1
        modeled = np.asarray(original_predict(lpm, parameters), dtype=float)
        return (modeled + prediction_calls * np.finfo(float).eps).tolist()

    def revisit_same_candidate(objective, initial, **kwargs):
        del kwargs
        first = objective(initial.copy())
        second = objective(initial.copy())
        assert second == first
        assert prediction_calls == 1
        return SimpleNamespace(
            x=initial.copy(),
            success=True,
            status=0,
            message="converged",
            nit=1,
            nfev=2,
        )

    monkeypatch.setattr(problem, "predict_for_lpm", slightly_drifting_prediction)
    monkeypatch.setattr("pyages.calibration.inversion.minimize", revisit_same_candidate)

    result = invert_lpm(problem, starts=[[25.0]])

    assert result.success
    assert prediction_calls == 3


def test_inversion_can_penalize_unsafe_convolution_proposals(monkeypatch) -> None:
    problem = _synthetic_problem()
    original_predict = problem.predict_for_lpm
    observed_penalty = None

    def reject_large_age(lpm, parameters):
        if float(parameters[0]) > 50.0:
            raise ConvolutionError("unsafe trial")
        return original_predict(lpm, parameters)

    def probe_invalid_then_return_valid(objective, initial, **kwargs):
        del initial, kwargs
        nonlocal observed_penalty
        observed_penalty = objective(np.asarray([75.0]))
        assert np.isfinite(objective(np.asarray([25.0])))
        return SimpleNamespace(
            x=np.asarray([25.0]),
            success=True,
            status=0,
            message="converged",
            nit=1,
            nfev=2,
        )

    monkeypatch.setattr(problem, "predict_for_lpm", reject_large_age)
    monkeypatch.setattr(
        "pyages.calibration.inversion.minimize",
        probe_invalid_then_return_valid,
    )

    result = invert_lpm(
        problem,
        starts=[[25.0]],
        penalize_convolution_errors=True,
    )

    assert result.success
    assert observed_penalty == pytest.approx(1.0e100)
    assert result.parameters["mu"] == pytest.approx(25.0)


def test_inversion_propagates_convolution_errors_by_default(monkeypatch) -> None:
    problem = _synthetic_problem()

    def reject_prediction(*args, **kwargs):
        raise ConvolutionError("strict trial")

    monkeypatch.setattr(problem, "predict_for_lpm", reject_prediction)

    with pytest.raises(ConvolutionError, match="strict trial"):
        invert_lpm(problem, starts=[[25.0]])


def test_bounded_powell_zero_direction_failure_uses_auditable_recovery(
    monkeypatch,
) -> None:
    problem = _synthetic_problem()
    calls = []

    def fail_then_recover(objective, initial, *, method, bounds, options):
        calls.append((method, dict(options)))
        if method == "Powell":
            raise ValueError(
                "zero-size array to reduction operation maximum which has no identity"
            )
        return SimpleNamespace(
            x=np.asarray([25.0]),
            success=True,
            status=0,
            message="converged",
            nit=3,
            nfev=7,
        )

    monkeypatch.setattr("pyages.calibration.inversion.minimize", fail_then_recover)

    result = invert_lpm(problem, options={"xtol": 1e-7, "ftol": 1e-9})

    assert result.success
    assert [method for method, _ in calls] == ["Powell", "Nelder-Mead"]
    assert calls[1][1]["xatol"] == pytest.approx(1e-7)
    assert calls[1][1]["fatol"] == pytest.approx(1e-9)
    assert "recovered with Nelder-Mead" in result.attempts[0].message


def test_powell_recovery_does_not_mask_other_value_errors(monkeypatch) -> None:
    problem = _synthetic_problem()

    def fail_with_unrelated_error(*args, **kwargs):
        raise ValueError("forward model failed")

    monkeypatch.setattr(
        "pyages.calibration.inversion.minimize", fail_with_unrelated_error
    )

    with pytest.raises(ValueError, match="forward model failed"):
        invert_lpm(problem)


def test_optimizer_options_merge_defaults_and_remain_detached(monkeypatch) -> None:
    problem = _synthetic_problem()
    captured = {}

    def capture_options(objective, initial, *, method, bounds, options):
        captured.update(method=method, bounds=bounds, options=dict(options))
        return SimpleNamespace(
            x=np.asarray([25.0]),
            success=True,
            status=0,
            message="converged",
            nit=2,
            nfev=3,
        )

    monkeypatch.setattr("pyages.calibration.inversion.minimize", capture_options)
    caller_options = {
        "maxiter": np.int64(7),
        "direc": np.eye(1),
    }

    result = invert_lpm(problem, options=caller_options)
    caller_options["maxiter"] = 99
    caller_options["direc"][0, 0] = 99.0

    assert captured["method"] == "Powell"
    assert captured["options"]["maxiter"] == 7
    assert captured["options"]["xtol"] == pytest.approx(1e-8)
    assert result.optimizer_options["maxiter"] == 7
    payload = result.to_dict()
    assert payload["optimizer_options"]["direc"] == [[1.0]]
    assert json.loads(json.dumps(payload, allow_nan=False)) == payload
    payload["optimizer_options"]["direc"][0][0] = -1.0
    assert result.to_dict()["optimizer_options"]["direc"] == [[1.0]]


@pytest.mark.parametrize(
    "candidate",
    [np.asarray([1.0, 2.0]), object()],
    ids=["wrong-shape", "not-numeric"],
)
def test_malformed_optimizer_candidate_raises_clean_error(
    monkeypatch, candidate
) -> None:
    problem = _synthetic_problem()

    def return_malformed_candidate(*args, **kwargs):
        return SimpleNamespace(
            x=candidate,
            success=True,
            status=0,
            message="malformed candidate",
            nit=1,
            nfev=1,
        )

    monkeypatch.setattr(
        "pyages.calibration.inversion.minimize", return_malformed_candidate
    )

    with pytest.raises(RuntimeError, match="Every inversion attempt"):
        invert_lpm(problem)
