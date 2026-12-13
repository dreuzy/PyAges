# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Focused contracts for temporal workflow preparation and orchestration."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest

from pyages.config.models import (
    MetropolisHastingsCfg,
    TemporalCalibrationCfg,
    TemporalOutputCfg,
    TemporalReportingCfg,
    TemporalRunCfg,
    TracerSourceCfg,
)
from pyages.workflows.runtime import begin_staged_result_run
from pyages.workflows.runtime import mh as runtime_mh
from pyages.workflows.runtime.calibration import (
    CalibrationMethodResult,
    CalibrationRunResults,
    record_calibration_failure_state,
)
from pyages.workflows.temporal import calibration as temporal_calibration
from pyages.workflows.temporal import cases as temporal_cases
from pyages.workflows.temporal import context as temporal_context
from pyages.workflows.temporal import reporting as temporal_reporting
from pyages.workflows.temporal import runner as temporal


def test_temporal_mh_delegates_one_chain_to_shared_runner(
    tmp_path, monkeypatch
) -> None:
    samples = object()
    output = tmp_path / "results"
    run_methods = Mock(
        return_value=CalibrationRunResults(
            (
                CalibrationMethodResult(
                    "Metropolis_Hastings", output, "target", samples=samples
                ),
            )
        )
    )
    monkeypatch.setattr(temporal_calibration, "run_calibration_methods", run_methods)

    temporal_calibration.run_model_calibration(
        object(),
        "exp",
        output,
        tmp_path / "lpm",
        TemporalCalibrationCfg(metropolis_hastings=MetropolisHastingsCfg(seed=42)),
    )

    run_methods.assert_called_once()
    request = run_methods.call_args.args[0]
    assert request.methods.metropolis_hastings.chains == 1
    assert request.layout.metropolis_hastings.directory == output
    assert request.layout.preparation_directory == output
    assert request.selection.metropolis_hastings is True


def test_temporal_enabled_multichain_delegates_with_fresh_stage_problems(
    tmp_path, monkeypatch
) -> None:
    pooled = object()
    output = tmp_path / "results"
    run_methods = Mock(
        return_value=CalibrationRunResults(
            (
                CalibrationMethodResult(
                    "Metropolis_Hastings", output, "target", samples=pooled
                ),
            )
        )
    )
    monkeypatch.setattr(temporal_calibration, "run_calibration_methods", run_methods)

    temporal_calibration.run_model_calibration(
        object(),
        "exp",
        output,
        tmp_path / "lpm",
        TemporalCalibrationCfg(
            metropolis_hastings=MetropolisHastingsCfg(
                seed=42,
                chains=2,
                diagnostics={"require_convergence": False},
            )
        ),
    )

    run_methods.assert_called_once()
    request = run_methods.call_args.args[0]
    assert request.methods.metropolis_hastings.chains == 2
    assert request.layout.metropolis_hastings.directory == output


def test_temporal_propagates_multichain_qualification_failure(
    tmp_path, monkeypatch
) -> None:
    from pyages.calibration.methods.mh import MHConvergenceError

    run_methods = Mock(
        side_effect=MHConvergenceError("mean did not converge; artifacts preserved")
    )
    monkeypatch.setattr(
        temporal_calibration,
        "run_calibration_methods",
        run_methods,
    )

    with pytest.raises(
        MHConvergenceError,
        match=r"mean.*preserved",
    ):
        temporal_calibration.run_model_calibration(
            object(),
            "exp",
            tmp_path / "results",
            tmp_path / "lpm",
            TemporalCalibrationCfg(
                metropolis_hastings=MetropolisHastingsCfg(
                    nsteps=5000,
                    seed=42,
                    chains=2,
                )
            ),
        )

    run_methods.assert_called_once()


def test_temporal_keeps_multi_method_concentration_figures_unambiguous(
    tmp_path, monkeypatch
) -> None:
    output = tmp_path / "results"
    simplex_samples = SimpleNamespace(get_param_names=lambda: ["mu"])
    mh_samples = SimpleNamespace(get_param_names=lambda: ["mu"])
    results = CalibrationRunResults(
        (
            CalibrationMethodResult(
                "forward_uncertainty_quantification",
                output / "forward_uncertainty_quantification",
                "target",
                samples=simplex_samples,
            ),
            CalibrationMethodResult(
                "Metropolis_Hastings",
                output,
                "target",
                samples=mh_samples,
            ),
        )
    )
    summary = Mock(return_value=object())
    diagnostics = Mock()
    monkeypatch.setattr(temporal_reporting, "plot_parameter_summary", summary)
    monkeypatch.setattr(
        temporal_reporting,
        "plot_concentration_diagnostics",
        diagnostics,
    )
    import matplotlib.pyplot as plt

    monkeypatch.setattr(plt, "close", Mock())

    temporal_reporting.render_calibration_results(
        object(),
        "exp",
        output,
        results,
        TemporalReportingCfg(distributions=True, concentrations_2d=True),
        posterior_draw_count=10,
    )

    assert [call.kwargs["directory"] for call in diagnostics.call_args_list] == [
        output / "forward_uncertainty_quantification",
        output,
    ]


def test_simplex_only_automatic_report_count_does_not_depend_on_mh(
    tmp_path, monkeypatch
) -> None:
    output = tmp_path / "results"
    samples = SimpleNamespace(
        frame=pd.DataFrame(index=range(7)),
        get_param_names=lambda: ["mu"],
    )
    results = CalibrationRunResults(
        (
            CalibrationMethodResult(
                "forward_uncertainty_quantification",
                output / "forward_uncertainty_quantification",
                "target",
                samples=samples,
            ),
        )
    )
    chronicles = Mock()
    monkeypatch.setattr(
        temporal_reporting,
        "export_calibrated_chronicles",
        chronicles,
    )

    temporal_reporting.render_calibration_results(
        object(),
        "exp",
        output,
        results,
        TemporalReportingCfg(temporal=True),
        posterior_draw_count=0,
        historical_mh_nsteps=None,
    )

    assert chronicles.call_args.kwargs["posterior_draw_count"] == 10


def test_temporal_mh_uses_an_explicit_fresh_seed_when_seed_is_null(
    monkeypatch,
) -> None:
    random_seed = Mock(return_value=987654321)
    monkeypatch.setattr(runtime_mh.secrets, "randbits", random_seed)

    config = runtime_mh.build_mh_config(MetropolisHastingsCfg(seed=None))

    assert config.seed == 987654321
    random_seed.assert_called_once_with(64)


def test_temporal_mh_preserves_a_fixed_seed(monkeypatch) -> None:
    random_seed = Mock(side_effect=AssertionError("fresh seed must not be requested"))
    monkeypatch.setattr(runtime_mh.secrets, "randbits", random_seed)

    config = runtime_mh.build_mh_config(MetropolisHastingsCfg(seed=42))

    assert config.seed == 42
    random_seed.assert_not_called()


def test_temporal_multiple_chains_use_the_same_run_seed_field(
    monkeypatch,
) -> None:
    random_seed = Mock(side_effect=AssertionError("fresh seed must not be drawn"))
    monkeypatch.setattr(runtime_mh.secrets, "randbits", random_seed)

    config = runtime_mh.build_mh_config(
        MetropolisHastingsCfg(
            seed=81, chains=2, diagnostics={"require_convergence": False}
        )
    )

    assert config.seed == 81
    random_seed.assert_not_called()


def test_successive_date_labels_preserve_close_distinct_dates() -> None:
    observations = SimpleNamespace(
        frame=pd.DataFrame(
            {
                "element": ["cfc11", "cfc11"],
                "concentration": [1.0, 2.0],
                "error": [0.1, 0.2],
                "unit": ["pptv", "pptv"],
                "date": [2005.4300001, 2005.4300002],
            }
        )
    )

    labels = [
        label
        for label, _frame in temporal_cases.build_case_frames(
            observations, "successive"
        )
    ]

    assert labels == ["date_2005_4300001", "date_2005_4300002"]


def test_load_concentrations_resolves_errors_after_optional_override(
    tmp_path, monkeypatch
) -> None:
    dataset = tmp_path / "observations.txt"
    pd.DataFrame(
        {
            "element": ["cfc11", "cfc12"],
            "concentration": [10.0, 20.0],
            "error": [0.0, 5.0],
            "unit": ["pptv", "pptv"],
            "date": [2010.0, 2010.0],
        }
    ).to_csv(dataset, sep="\t", index=False)
    resolved = Mock()
    monkeypatch.setattr(temporal_context, "resolve_observation_errors", resolved)

    observations = temporal_context._load_concentrations(dataset, error_rel=0.2)

    assert observations.frame["error"].tolist() == [2.0, 4.0]
    resolved.assert_called_once_with(
        observations,
        missing_error_relative_fraction=0.01,
    )


def test_run_temporal_writes_effective_observations_and_manifest(
    tmp_path, monkeypatch
) -> None:
    result_run = begin_staged_result_run(tmp_path / "results")
    output = result_run.working_directory
    observations = SimpleNamespace(
        frame=pd.DataFrame(
            {
                "element": ["cfc11"],
                "concentration": [1.0],
                "error": [0.1],
                "unit": ["pptv"],
                "date": [2010.0],
            }
        ),
        observation_tracer_names=lambda: ["cfc11"],
        error_provenance=[],
    )
    context = SimpleNamespace(
        config_path=tmp_path / "config.yaml",
        dataset_path=tmp_path / "observations.txt",
        mode="span",
        models=["exp"],
        lpm_directory=tmp_path / "lpm",
        observations=observations,
        result_run=result_run,
        output_directory=output,
        params=SimpleNamespace(
            data=SimpleNamespace(error_rel=None, missing_error_rel=0.01),
            run=TemporalRunCfg(),
            tracers=TracerSourceCfg(),
            calibration=SimpleNamespace(
                metropolis_hastings=MetropolisHastingsCfg(seed=1)
            ),
            reporting=SimpleNamespace(),
        ),
    )
    manifest = Mock()
    promote = Mock(return_value=result_run.result_directory)
    case_directory = output / "span_full"
    monkeypatch.setattr(temporal, "prepare_context", lambda _path: context)
    monkeypatch.setattr(
        temporal,
        "_run_temporal_cases",
        lambda *_args, **_kwargs: [case_directory],
    )
    monkeypatch.setattr(temporal, "write_result_manifest", manifest)
    monkeypatch.setattr(temporal, "promote_result_run", promote)

    result = temporal.run_temporal(context.config_path)

    assert result == result_run.result_directory / "span_full"
    written = pd.read_table(output / "concentrations.txt")
    pd.testing.assert_frame_equal(written, observations.frame)
    assert manifest.call_args.kwargs["input_paths"][0] == context.dataset_path
    assert manifest.call_args.kwargs["details"]["observation_error_policy"] == {
        "error_rel": None,
        "missing_error_rel": 0.01,
        "transformations": [],
    }
    assert manifest.call_args.kwargs["run_id"] == result_run.run_id
    promote.assert_called_once_with(result_run)


@pytest.mark.parametrize(
    "error_type",
    ["MHConvergenceError", "MHProposalEvaluationError"],
)
def test_run_temporal_manifests_a_terminal_mh_failure(
    tmp_path, monkeypatch, error_type
) -> None:
    from pyages.calibration.methods import mh

    result_run = begin_staged_result_run(tmp_path / "results")
    output = result_run.working_directory
    observations = SimpleNamespace(
        frame=pd.DataFrame(
            {
                "element": ["cfc11"],
                "concentration": [1.0],
                "error": [0.1],
                "unit": ["pptv"],
                "date": [2010.0],
            }
        ),
        observation_tracer_names=lambda: ["cfc11"],
        error_provenance=[],
    )
    context = SimpleNamespace(
        config_path=tmp_path / "config.yaml",
        dataset_path=tmp_path / "observations.txt",
        mode="span",
        models=["exp"],
        lpm_directory=tmp_path / "lpm",
        observations=observations,
        result_run=result_run,
        output_directory=output,
        params=SimpleNamespace(
            data=SimpleNamespace(error_rel=None, missing_error_rel=0.01),
            run=TemporalRunCfg(),
            tracers=TracerSourceCfg(),
            calibration=SimpleNamespace(
                metropolis_hastings=MetropolisHastingsCfg(seed=1)
            ),
            reporting=SimpleNamespace(),
        ),
    )
    exception_type = getattr(mh, error_type)
    error = exception_type("MH run failed; artifacts preserved")
    record_calibration_failure_state(
        error,
        CalibrationRunResults(
            (
                CalibrationMethodResult(
                    "forward_uncertainty_quantification",
                    output / "span_full" / "exp" / "forward_uncertainty_quantification",
                    "target",
                    samples=object(),
                ),
            )
        ),
    )
    preserve = Mock()

    def preserve_evidence(_run, *, error, **_kwargs):
        error.add_note(f"Preserved result evidence: {result_run.result_directory}")

    preserve.side_effect = preserve_evidence

    def fail_after_start(*_args, written_case_directories, **_kwargs):
        written_case_directories.append(output / "span_full")
        raise error

    monkeypatch.setattr(temporal, "prepare_context", lambda _path: context)
    monkeypatch.setattr(temporal, "_run_temporal_cases", fail_after_start)
    monkeypatch.setattr(temporal, "preserve_failure_result", preserve)
    success_manifest = Mock()
    monkeypatch.setattr(temporal, "write_result_manifest", success_manifest)

    with pytest.raises(exception_type, match=r"MH run failed.*preserved"):
        temporal.run_temporal(context.config_path)

    success_manifest.assert_not_called()
    assert preserve.call_args.args == (result_run,)
    assert preserve.call_args.kwargs["error"] is error
    assert preserve.call_args.kwargs["workflow"] == "temporal"
    assert preserve.call_args.kwargs["details"]["case_directories"] == ["span_full"]
    assert preserve.call_args.kwargs["details"][
        "calibrations_completed_before_failure"
    ] == ["forward_uncertainty_quantification"]
    assert preserve.call_args.kwargs["details"]["calibrations_attempted"] == [
        "Metropolis_Hastings"
    ]
    assert error.__notes__ == [
        f"Preserved result evidence: {result_run.result_directory}"
    ]


def test_prepare_temporal_context_does_not_stage_before_missing_dataset_failure(
    tmp_path, monkeypatch
) -> None:
    config_path = tmp_path / "config.yaml"
    results_root = tmp_path / "results"
    params = SimpleNamespace(
        data=SimpleNamespace(file="missing.txt"),
        output=TemporalOutputCfg(
            use_default=False,
            directory=str(results_root),
            study_name="audit",
        ),
        tracers=TracerSourceCfg(),
        workflow=SimpleNamespace(mode="span"),
    )
    begin = Mock()
    expected_output = results_root / "audit" / "missing" / "span"
    monkeypatch.setattr(
        temporal_context, "configuration_directory", lambda _path: tmp_path
    )
    monkeypatch.setattr(
        temporal_context,
        "_load_params_validated",
        lambda _path: params,
    )
    begin.return_value = SimpleNamespace(working_directory=expected_output)
    monkeypatch.setattr(temporal_context, "begin_staged_result_run", begin)

    with pytest.raises(FileNotFoundError, match="Dataset file not found"):
        temporal_context.prepare_context(config_path)

    begin.assert_not_called()


def test_prepare_temporal_context_does_not_precreate_public_leaf(
    tmp_path, monkeypatch
) -> None:
    config_path = tmp_path / "config.yaml"
    dataset_path = tmp_path / "observations.tsv"
    dataset_path.write_text("unused\n", encoding="utf-8")
    results_root = tmp_path / "results"
    params = SimpleNamespace(
        data=SimpleNamespace(
            file=dataset_path.name,
            error_rel=None,
            missing_error_rel=0.01,
        ),
        output=TemporalOutputCfg(
            use_default=False,
            directory=str(results_root),
            study_name="audit",
        ),
        tracers=TracerSourceCfg(),
        workflow=SimpleNamespace(mode="span"),
        lpm=SimpleNamespace(),
    )
    expected_public = results_root / "audit" / dataset_path.stem / "span"
    handle = SimpleNamespace(working_directory=tmp_path / "stage")

    def begin(directory):
        assert directory == expected_public
        assert not directory.exists()
        return handle

    monkeypatch.setattr(
        temporal_context, "configuration_directory", lambda _path: tmp_path
    )
    monkeypatch.setattr(
        temporal_context,
        "_load_params_validated",
        lambda _path: params,
    )
    monkeypatch.setattr(
        temporal_context,
        "_resolve_lpms",
        lambda *_args: (["exp"], tmp_path / "lpms"),
    )
    monkeypatch.setattr(
        temporal_context,
        "_load_concentrations",
        lambda *_args: object(),
    )
    monkeypatch.setattr(temporal_context, "begin_staged_result_run", begin)

    context = temporal_context.prepare_context(config_path)

    assert context.result_run is handle
    assert context.output_directory == handle.working_directory
    assert expected_public.parent.is_dir()
    assert not expected_public.exists()
