# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for workflow-neutral calibration execution."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from pyages.calibration.methods.mh import (
    MHConvergenceError,
    MHProposalEvaluationError,
)
from pyages.config.models import (
    DeterministicInversionCfg,
    MetropolisHastingsCfg,
    SimplexCfg,
)
from pyages.config.runtime import DisplayOptions
from pyages.workflows.runtime import calibration as runtime_calibration


def _display(directory: Path) -> DisplayOptions:
    display = DisplayOptions()
    display.directory = directory
    return display


def _layout(tmp_path: Path) -> runtime_calibration.ResultLayout:
    destination = runtime_calibration.CalibrationResultDestination
    return runtime_calibration.ResultLayout(
        preparation_directory=tmp_path / "preparation",
        deterministic_inversion=destination(tmp_path / "Deterministic_Inversion"),
        simplex=destination(tmp_path / "forward_uncertainty_quantification"),
        metropolis_hastings=destination(tmp_path / "Metropolis_Hastings"),
    )


def _request(
    tmp_path: Path,
    selection: runtime_calibration.CalibrationSelection,
) -> runtime_calibration.CalibrationRequest:
    return runtime_calibration.CalibrationRequest(
        target=runtime_calibration.CalibrationTargetSpec(object(), "exp"),
        selection=selection,
        methods=runtime_calibration.CalibrationMethodConfigs(
            deterministic_inversion=DeterministicInversionCfg(),
            simplex=SimplexCfg(),
            metropolis_hastings=MetropolisHastingsCfg(),
        ),
        layout=_layout(tmp_path),
        display_factory=_display,
    )


def test_execution_prepares_once_and_isolates_every_method_and_mh_stage(
    tmp_path, monkeypatch
) -> None:
    signature = SimpleNamespace(sha256="target-digest")
    clones: list[SimpleNamespace] = []

    def clone_prepared(*, display_options):
        problem = SimpleNamespace(
            directory=Path(display_options.directory),
            target_signature=lambda: signature,
        )
        clones.append(problem)
        return problem

    template = SimpleNamespace(
        ensure_prepared=Mock(),
        target_signature=Mock(return_value=signature),
        clone_prepared=Mock(side_effect=clone_prepared),
    )
    problem_class = Mock(return_value=SimpleNamespace(prepare=lambda: template))
    monkeypatch.setattr(runtime_calibration, "CalibrationProblem", problem_class)

    inversion = SimpleNamespace(to_dict=lambda: {"success": True})
    invert = Mock(return_value=inversion)
    monkeypatch.setattr(runtime_calibration, "invert_lpm", invert)

    simplex_samples = object()
    simplex_method = SimpleNamespace(run=Mock(return_value=simplex_samples))
    simplex_class = Mock(return_value=simplex_method)
    monkeypatch.setattr(runtime_calibration, "Simplex", simplex_class)
    write_calibrated = Mock()
    monkeypatch.setattr(
        runtime_calibration, "write_calibrated_result", write_calibrated
    )

    mh_samples = object()

    def run_mh(_config, output_directory, problem_builder):
        problem_builder(output_directory / "initialization")
        problem_builder(output_directory / "chains" / "chain_001")
        return mh_samples

    mh = Mock(side_effect=run_mh)
    monkeypatch.setattr(runtime_calibration, "run_mh_calibration", mh)

    results = runtime_calibration.run_calibration_methods(
        _request(
            tmp_path,
            runtime_calibration.CalibrationSelection(
                deterministic_inversion=True,
                simplex=True,
                metropolis_hastings=True,
            ),
        )
    )

    problem_class.assert_called_once()
    assert (
        Path(problem_class.call_args.kwargs["display_options"].directory)
        == tmp_path / "preparation"
    )
    assert [problem.directory for problem in clones] == [
        tmp_path / "Deterministic_Inversion",
        tmp_path / "forward_uncertainty_quantification",
        tmp_path / "Metropolis_Hastings" / "initialization",
        tmp_path / "Metropolis_Hastings" / "chains" / "chain_001",
    ]
    assert len({id(problem) for problem in clones}) == 4
    assert results.completed_methods == (
        "Deterministic_Inversion",
        "forward_uncertainty_quantification",
        "Metropolis_Hastings",
    )
    assert results.deterministic_inversion is inversion
    assert results.sample_tables == {
        "forward_uncertainty_quantification": simplex_samples,
        "Metropolis_Hastings": mh_samples,
    }
    write_calibrated.assert_called_once_with(
        simplex_method,
        clones[1],
        simplex_samples,
    )


@pytest.mark.parametrize(
    "error_type",
    [MHConvergenceError, MHProposalEvaluationError],
)
def test_mh_failure_exposes_methods_completed_before_the_gate(
    tmp_path, monkeypatch, error_type
) -> None:
    signature = SimpleNamespace(sha256="target-digest")
    template = SimpleNamespace(
        ensure_prepared=Mock(),
        target_signature=Mock(return_value=signature),
        clone_prepared=Mock(
            side_effect=lambda **_kwargs: SimpleNamespace(
                target_signature=lambda: signature
            )
        ),
    )
    monkeypatch.setattr(
        runtime_calibration,
        "CalibrationProblem",
        Mock(return_value=SimpleNamespace(prepare=lambda: template)),
    )
    simplex_samples = object()
    monkeypatch.setattr(
        runtime_calibration,
        "Simplex",
        Mock(return_value=SimpleNamespace(run=Mock(return_value=simplex_samples))),
    )
    monkeypatch.setattr(runtime_calibration, "write_calibrated_result", Mock())
    failure = error_type("MH run failed")
    monkeypatch.setattr(
        runtime_calibration,
        "run_mh_calibration",
        Mock(side_effect=failure),
    )

    with pytest.raises(error_type) as caught:
        runtime_calibration.run_calibration_methods(
            _request(
                tmp_path,
                runtime_calibration.CalibrationSelection(
                    simplex=True,
                    metropolis_hastings=True,
                ),
            )
        )

    completed = runtime_calibration.calibration_failure_state(caught.value).completed
    assert list(completed.completed_methods) == ["forward_uncertainty_quantification"]


def test_execution_skips_target_preparation_when_no_method_is_enabled(
    tmp_path, monkeypatch
) -> None:
    problem = Mock(side_effect=AssertionError("target must not be prepared"))
    monkeypatch.setattr(runtime_calibration, "CalibrationProblem", problem)

    results = runtime_calibration.run_calibration_methods(
        _request(tmp_path, runtime_calibration.CalibrationSelection())
    )

    assert results.method_results == ()
    problem.assert_not_called()


def test_execution_rejects_a_clone_with_a_changed_scientific_target(
    tmp_path, monkeypatch
) -> None:
    expected = SimpleNamespace(sha256="expected")
    changed = SimpleNamespace(sha256="changed")
    template = SimpleNamespace(
        ensure_prepared=Mock(),
        target_signature=Mock(return_value=expected),
        clone_prepared=Mock(
            return_value=SimpleNamespace(target_signature=lambda: changed)
        ),
    )
    monkeypatch.setattr(
        runtime_calibration,
        "CalibrationProblem",
        Mock(return_value=SimpleNamespace(prepare=lambda: template)),
    )
    invert = Mock(side_effect=AssertionError("inversion must not start"))
    monkeypatch.setattr(runtime_calibration, "invert_lpm", invert)

    with pytest.raises(RuntimeError, match="changed the scientific target"):
        runtime_calibration.run_calibration_methods(
            _request(
                tmp_path,
                runtime_calibration.CalibrationSelection(deterministic_inversion=True),
            )
        )

    invert.assert_not_called()


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        (
            ValueError("Concentrations must contain at least one observation"),
            "at least one observation",
        ),
        (ValueError("LPM calibration bounds are invalid"), "bounds are invalid"),
        (ValueError("LPM parameter is not invertible"), "not invertible"),
        (FileNotFoundError("Required tracer data are missing"), "data are missing"),
    ],
)
def test_execution_preserves_explicit_scientific_errors_and_stops_later_methods(
    tmp_path, monkeypatch, failure, message
) -> None:
    signature = SimpleNamespace(sha256="target-digest")
    template = SimpleNamespace(
        ensure_prepared=Mock(),
        target_signature=Mock(return_value=signature),
        clone_prepared=Mock(
            return_value=SimpleNamespace(target_signature=lambda: signature)
        ),
    )
    monkeypatch.setattr(
        runtime_calibration,
        "CalibrationProblem",
        Mock(return_value=SimpleNamespace(prepare=lambda: template)),
    )
    monkeypatch.setattr(
        runtime_calibration,
        "invert_lpm",
        Mock(side_effect=failure),
    )
    simplex = Mock(side_effect=AssertionError("Simplex must not start"))
    mh = Mock(side_effect=AssertionError("MH must not start"))
    monkeypatch.setattr(runtime_calibration, "Simplex", simplex)
    monkeypatch.setattr(runtime_calibration, "run_mh_calibration", mh)

    with pytest.raises(type(failure), match=message) as caught:
        runtime_calibration.run_calibration_methods(
            _request(
                tmp_path,
                runtime_calibration.CalibrationSelection(
                    deterministic_inversion=True,
                    simplex=True,
                    metropolis_hastings=True,
                ),
            )
        )

    assert caught.value is failure
    simplex.assert_not_called()
    mh.assert_not_called()
