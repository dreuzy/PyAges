# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Focused orchestration tests for the installed single-date workflow."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest

import pyages.reporting.plots as workflow_plots
from pyages.calibration.schema import FORWARD_UNCERTAINTY_METHOD
from pyages.config.models import MetropolisHastingsCfg
from pyages.workflows.runtime import begin_staged_result_run
from pyages.workflows.runtime.calibration import (
    CalibrationMethodResult,
    CalibrationRunResults,
    CalibrationSelection,
    record_calibration_failure_state,
)
from pyages.workflows.single_date import calibration as single_calibration
from pyages.workflows.single_date import context as single_context
from pyages.workflows.single_date import reporting as single_reporting
from pyages.workflows.single_date import runner as single_date


def _context(tmp_path, *, staged=False, **overrides):
    parameters = {
        "dataset_label": None,
        "dataset_name": "audit_case.txt",
        "dataset_year": 2010,
        "dataset_data_dir": tmp_path / "data",
        "missing_error_rel": 0.01,
        "lpm_model_name": "exp",
        "directory_lpm": tmp_path / "lpm",
        "tracer_data_dir": tmp_path / "tracers",
        "run_reachable_concentrations": False,
        "reachable_concentration_nmodels": 10,
        "run_simplex": False,
        "run_deterministic_inversion": False,
        "run_metropolis_hastings": False,
        "run_objective_function": False,
        "objective_function_nmodels": 10,
        "mh_nsteps": 5000,
        "mh_burn_in": 0.2,
        "mh_thinning": 10,
        "mh_seed": 12345,
        "mh_prior_option": False,
        "mh_likelihood": True,
        "mh_display_traj": False,
        "mh_chains": 1,
    }
    parameters.update(overrides)
    params = SimpleNamespace(
        data=SimpleNamespace(
            label=parameters["dataset_label"],
            name=parameters["dataset_name"],
            year=parameters["dataset_year"],
            data_dir=parameters["dataset_data_dir"],
            missing_error_rel=parameters["missing_error_rel"],
            verbose=False,
        ),
        lpm=SimpleNamespace(
            models=[parameters["lpm_model_name"]],
            directory=parameters["directory_lpm"],
            directory_override=parameters["directory_lpm"],
        ),
        tracers=SimpleNamespace(data_directory=parameters["tracer_data_dir"]),
        run=SimpleNamespace(
            reachable_concentrations=parameters["run_reachable_concentrations"],
            simplex=parameters["run_simplex"],
            deterministic_inversion=parameters["run_deterministic_inversion"],
            metropolis_hastings=parameters["run_metropolis_hastings"],
            objective_function=parameters["run_objective_function"],
        ),
        reachable_concentrations=SimpleNamespace(
            nmodels=parameters["reachable_concentration_nmodels"]
        ),
        objective_function=SimpleNamespace(
            nmodels=parameters["objective_function_nmodels"]
        ),
        calibration=SimpleNamespace(
            deterministic_inversion=SimpleNamespace(
                loss="l2",
                scale="uncertainty",
                relative_floor=1.0e-300,
                optimizer="powell",
            ),
            metropolis_hastings=MetropolisHastingsCfg(
                nsteps=parameters["mh_nsteps"],
                burn_in=parameters["mh_burn_in"],
                thinning=parameters["mh_thinning"],
                seed=parameters["mh_seed"],
                prior_option=parameters["mh_prior_option"],
                likelihood=parameters["mh_likelihood"],
                display_traj=parameters["mh_display_traj"],
                chains=parameters["mh_chains"],
                diagnostics={"require_convergence": False},
            ),
            simplex=SimpleNamespace(init_multiples_n=3, fuq_n=30),
        ),
    )
    output_directory = tmp_path / "results"
    result_run = None
    if staged:
        result_run = begin_staged_result_run(output_directory)
        output_directory = result_run.working_directory
    context = SimpleNamespace(
        config_path=tmp_path / "config.yaml",
        params=params,
        output_directory=output_directory,
        observations=SimpleNamespace(
            observation_tracer_names=lambda: ["cfc11"],
            error_provenance=[],
            frame=pd.DataFrame(
                {"element": ["cfc11"], "date": [2010.0], "concentration": [1.0]}
            ),
        ),
        live_display=SimpleNamespace(),
        saved_display=SimpleNamespace(directory=output_directory),
        plots=SimpleNamespace(
            show=Mock(), close=Mock(), close_all=Mock(), finish=Mock()
        ),
    )
    if result_run is not None:
        context.result_run = result_run
    return context


def test_single_date_calibration_exposes_only_current_entry_points() -> None:
    assert single_calibration.__all__ == [
        "reachable_concentrations",
        "run_all_calibrations",
    ]
    for removed_name in (
        "_run_simplex",
        "run_deterministic_inversion",
        "_run_metropolis_hastings",
        "run_calibrations",
    ):
        assert not hasattr(single_calibration, removed_name)


def test_single_date_mh_delegates_one_chain_to_common_runner(
    tmp_path, monkeypatch
) -> None:
    context = _context(tmp_path, run_metropolis_hastings=True)
    samples = object()
    run_methods = Mock(
        return_value=CalibrationRunResults(
            (
                CalibrationMethodResult(
                    "Metropolis_Hastings",
                    context.output_directory / "Metropolis_Hastings",
                    "target",
                    samples=samples,
                ),
            )
        )
    )
    monkeypatch.setattr(single_calibration, "run_calibration_methods", run_methods)

    result = single_calibration.run_all_calibrations(context)

    assert result.sample_tables == {"Metropolis_Hastings": samples}
    workflow_config = context.params.calibration.metropolis_hastings
    output = context.output_directory / "Metropolis_Hastings"
    request = run_methods.call_args.args[0]
    assert request.target.observations is context.observations
    assert request.target.lpm_type == "exp"
    assert request.methods.metropolis_hastings is workflow_config
    assert request.layout.metropolis_hastings.directory == output
    assert request.selection.metropolis_hastings is True


def test_single_date_multiple_chains_delegate_with_a_fresh_problem_builder(
    tmp_path, monkeypatch
) -> None:
    context = _context(tmp_path, mh_chains=2, run_metropolis_hastings=True)
    pooled = object()
    run_methods = Mock(
        return_value=CalibrationRunResults(
            (
                CalibrationMethodResult(
                    "Metropolis_Hastings",
                    context.output_directory / "Metropolis_Hastings",
                    "target",
                    samples=pooled,
                ),
            )
        )
    )
    monkeypatch.setattr(single_calibration, "run_calibration_methods", run_methods)

    result = single_calibration.run_all_calibrations(context)

    assert result.sample_tables == {"Metropolis_Hastings": pooled}
    output = context.output_directory / "Metropolis_Hastings"
    request = run_methods.call_args.args[0]
    assert request.methods.metropolis_hastings.chains == 2
    assert request.layout.metropolis_hastings.directory == output


def test_single_date_propagates_multichain_qualification_failure(
    tmp_path, monkeypatch
) -> None:
    context = _context(
        tmp_path,
        mh_chains=2,
        run_metropolis_hastings=True,
    )
    from pyages.calibration.methods.mh import MHConvergenceError

    failure = MHConvergenceError("mu did not converge; artifacts preserved")
    run_methods = Mock(side_effect=failure)
    monkeypatch.setattr(single_calibration, "run_calibration_methods", run_methods)

    with pytest.raises(MHConvergenceError, match=r"mu.*preserved"):
        single_calibration.run_all_calibrations(context)

    run_methods.assert_called_once()


def test_run_all_calibrations_respects_independent_enable_flags(
    tmp_path, monkeypatch
) -> None:
    context = _context(
        tmp_path,
        run_simplex=True,
        run_metropolis_hastings=True,
    )
    simplex_result = object()
    mh_result = object()
    expected = CalibrationRunResults(
        (
            CalibrationMethodResult(
                "Simplex",
                context.output_directory / "Simplex",
                "target",
                samples=simplex_result,
            ),
            CalibrationMethodResult(
                "Metropolis_Hastings",
                context.output_directory / "Metropolis_Hastings",
                "target",
                samples=mh_result,
            ),
        )
    )
    run_methods = Mock(return_value=expected)
    monkeypatch.setattr(single_calibration, "run_calibration_methods", run_methods)

    returned = single_calibration.run_all_calibrations(context)

    assert returned is expected
    assert returned.sample_tables == {
        "Simplex": simplex_result,
        "Metropolis_Hastings": mh_result,
    }
    assert run_methods.call_args.args[0].selection == CalibrationSelection(
        simplex=True,
        metropolis_hastings=True,
    )


def test_deterministic_workflow_serializes_the_configured_objective(
    tmp_path, monkeypatch
) -> None:
    context = _context(tmp_path, run_deterministic_inversion=True)
    result = SimpleNamespace(
        to_dict=lambda: {
            "objective_name": "relative_l1",
            "objective_value": 0.25,
            "loss": "l1",
            "scale": "relative",
            "relative_floor": 1.0e-12,
            "chi_square": 4.0,
            "normalized_residual_rms": 2.0,
            "obj_function": 2.0,
        }
    )
    context.params.calibration.deterministic_inversion = SimpleNamespace(
        loss="l1",
        scale="relative",
        relative_floor=1.0e-12,
        optimizer="powell",
    )
    run_methods = Mock(
        return_value=CalibrationRunResults(
            (
                CalibrationMethodResult(
                    "Deterministic_Inversion",
                    context.output_directory / "Deterministic_Inversion",
                    "target",
                    inversion=result,
                ),
            )
        )
    )
    monkeypatch.setattr(single_calibration, "run_calibration_methods", run_methods)

    returned = single_calibration.run_all_calibrations(context)

    assert returned.deterministic_inversion is result
    request = run_methods.call_args.args[0]
    assert request.methods.deterministic_inversion.loss == "l1"
    assert request.methods.deterministic_inversion.scale == "relative"
    assert request.selection.deterministic_inversion is True


def test_case_label_prefers_explicit_label_and_normalizes_filename() -> None:
    assert (
        single_reporting.case_label(
            SimpleNamespace(
                data=SimpleNamespace(label="Published case", name="ignored.txt")
            )
        )
        == "Published case"
    )
    assert (
        single_reporting.case_label(
            SimpleNamespace(data=SimpleNamespace(label=None, name="audit_case.txt"))
        )
        == "audit case"
    )


def test_render_summary_writes_model_space_and_parameter_figures(
    tmp_path, monkeypatch
) -> None:
    context = _context(tmp_path)
    context.output_directory.mkdir()
    model_space_figure = object()
    parameter_figure = object()
    model_space = Mock(return_value=model_space_figure)
    parameters = Mock(return_value=parameter_figure)
    monkeypatch.setattr(workflow_plots, "plot_single_date_model_space", model_space)
    monkeypatch.setattr(workflow_plots, "plot_parameter_summary", parameters)
    posterior = SimpleNamespace(get_param_names=lambda: ["mu"])
    reachable = pd.DataFrame({"cfc11": [1.0]})

    single_reporting.render_summary(context, reachable, {"MH": posterior})

    model_space.assert_called_once()
    assert model_space.call_args.kwargs["filename"].name == "01_data_model_space.png"
    parameters.assert_called_once()
    assert parameters.call_args.kwargs["param_names"] == ["mu"]
    assert parameters.call_args.kwargs["filename"].name == "02_parameter_summary.png"
    assert context.plots.show.call_count == 2
    assert context.plots.close.call_args_list[0].args == (model_space_figure,)
    assert context.plots.close.call_args_list[1].args == (parameter_figure,)


def test_render_summary_is_a_noop_without_calibrations(tmp_path) -> None:
    context = _context(tmp_path)

    single_reporting.render_summary(context, pd.DataFrame(), {})

    context.plots.show.assert_not_called()
    context.plots.close.assert_not_called()


def test_objective_analysis_builds_table_and_figure(tmp_path, monkeypatch) -> None:
    context = _context(tmp_path, run_objective_function=True)
    context.output_directory.mkdir()
    objective = pd.DataFrame({"mu": [1.0, 2.0], "obj_function": [3.0, 4.0]})
    sampling = SimpleNamespace(
        compute_concentrations=Mock(),
        objective_function_build=Mock(),
        objective_function_frame=lambda: objective,
        parameter_names=lambda: ["mu"],
    )
    sampling_class = Mock(return_value=sampling)
    figure = object()
    plot = Mock(return_value=figure)
    monkeypatch.setattr(single_reporting, "SystematicSampling", sampling_class)
    monkeypatch.setattr(workflow_plots, "plot_objective_summary", plot)

    single_reporting.run_objective_analysis(context, {"MH": object()})

    sampling.compute_concentrations.assert_called_once_with()
    sampling.objective_function_build.assert_called_once_with()
    written = pd.read_table(context.output_directory / "objective_function_grid.txt")
    pd.testing.assert_frame_equal(written, objective)
    assert plot.call_args.kwargs["param_names"] == ["mu"]
    context.plots.show.assert_called_once_with()
    context.plots.close.assert_called_once_with(figure)


def test_concentration_output_exports_completed_results_without_reloading_files(
    tmp_path, monkeypatch
) -> None:
    context = _context(tmp_path)
    results = object()
    export = Mock()
    monkeypatch.setattr(single_reporting, "export_calibrated_results", export)

    single_reporting.write_concentration_outputs(context, {"MH": results})

    export.assert_called_once_with(
        context.observations,
        results,
        "MH",
        context.saved_display,
        posterior_draw_count=10,
        tracer_data_dir=context.params.tracers.data_directory,
        include_concentration_histories=False,
    )


def test_run_single_date_orchestrates_steps_and_manifest(tmp_path, monkeypatch) -> None:
    context = _context(tmp_path, staged=True)
    calibrated = {"Simplex": object(), "Metropolis_Hastings": object()}
    calibration_results = CalibrationRunResults(
        tuple(
            CalibrationMethodResult(
                method,
                context.output_directory / method,
                "target",
                samples=samples,
            )
            for method, samples in calibrated.items()
        )
    )
    reachable = pd.DataFrame({"cfc11": [1.0]})
    render = Mock()
    objective = Mock()
    concentration_outputs = Mock()
    manifest = Mock()
    promote = Mock(return_value=context.result_run.result_directory)
    monkeypatch.setattr(
        single_date, "prepare_context", lambda *_args, **_kwargs: context
    )
    monkeypatch.setattr(single_date, "reachable_concentrations", lambda _ctx: reachable)
    monkeypatch.setattr(
        single_date, "run_all_calibrations", lambda _ctx: calibration_results
    )
    monkeypatch.setattr(single_date, "render_summary", render)
    monkeypatch.setattr(single_date, "run_objective_analysis", objective)
    monkeypatch.setattr(
        single_date, "write_concentration_outputs", concentration_outputs
    )
    monkeypatch.setattr(single_date, "write_result_manifest", manifest)
    monkeypatch.setattr(single_date, "promote_result_run", promote)

    result = single_date.run_single_date(context.config_path, force_inline=True)

    assert result == context.result_run.result_directory
    render.assert_called_once_with(context, reachable, calibrated)
    objective.assert_called_once_with(context, calibrated)
    concentration_outputs.assert_called_once_with(context, calibrated)
    context.plots.finish.assert_called_once_with()
    context.plots.close_all.assert_not_called()
    assert manifest.call_args.kwargs["details"]["dataset_year"] == 2010
    assert manifest.call_args.kwargs["details"]["observation_error_policy"] == {
        "missing_error_rel": 0.01,
        "transformations": [],
    }
    assert manifest.call_args.kwargs["details"]["calibrations"] == [
        "Metropolis_Hastings",
        "Simplex",
    ]
    assert manifest.call_args.kwargs["run_id"] == context.result_run.run_id
    promote.assert_called_once_with(context.result_run)


def test_run_single_date_requires_a_configuration_path() -> None:
    try:
        single_date.run_single_date(None)
    except ValueError as error:
        assert "params_path is required" in str(error)
    else:
        raise AssertionError("run_single_date(None) must fail")


def test_run_single_date_closes_figures_and_keeps_manifest_absent_on_failure(
    tmp_path, monkeypatch
) -> None:
    context = _context(tmp_path, staged=True)
    manifest = Mock()
    monkeypatch.setattr(
        single_date, "prepare_context", lambda *_args, **_kwargs: context
    )
    monkeypatch.setattr(
        single_date,
        "reachable_concentrations",
        Mock(side_effect=RuntimeError("calculation failed")),
    )
    monkeypatch.setattr(single_date, "write_result_manifest", manifest)

    with pytest.raises(RuntimeError, match="calculation failed"):
        single_date.run_single_date(context.config_path)

    context.plots.close_all.assert_called_once_with()
    context.plots.finish.assert_not_called()
    manifest.assert_not_called()


@pytest.mark.parametrize(
    "error_type",
    ["MHConvergenceError", "MHProposalEvaluationError"],
)
def test_run_single_date_manifests_a_terminal_mh_failure(
    tmp_path, monkeypatch, error_type
) -> None:
    from pyages.calibration.methods import mh

    context = _context(
        tmp_path,
        staged=True,
        run_metropolis_hastings=True,
    )
    exception_type = getattr(mh, error_type)
    error = exception_type("MH run failed; artifacts preserved")
    success_manifest = Mock()
    preserve = Mock()

    def preserve_evidence(_run, *, error, **_kwargs):
        error.add_note(
            f"Preserved result evidence: {context.result_run.result_directory}"
        )

    preserve.side_effect = preserve_evidence
    monkeypatch.setattr(
        single_date, "prepare_context", lambda *_args, **_kwargs: context
    )
    monkeypatch.setattr(single_date, "reachable_concentrations", lambda _ctx: None)
    monkeypatch.setattr(single_date, "run_all_calibrations", Mock(side_effect=error))
    monkeypatch.setattr(single_date, "write_result_manifest", success_manifest)
    monkeypatch.setattr(single_date, "preserve_failure_result", preserve)

    with pytest.raises(exception_type, match=r"MH run failed.*preserved"):
        single_date.run_single_date(context.config_path)

    success_manifest.assert_not_called()
    assert preserve.call_args.args == (context.result_run,)
    assert preserve.call_args.kwargs["error"] is error
    assert preserve.call_args.kwargs["workflow"] == "single_date"
    assert preserve.call_args.kwargs["details"]["calibrations"] == []
    assert preserve.call_args.kwargs["details"]["calibrations_attempted"] == [
        "Metropolis_Hastings"
    ]
    assert error.__notes__ == [
        f"Preserved result evidence: {context.result_run.result_directory}"
    ]
    context.plots.close_all.assert_called_once_with()
    context.plots.finish.assert_not_called()


def test_prepare_context_does_not_stage_when_observations_cannot_be_loaded(
    tmp_path, monkeypatch
) -> None:
    output = tmp_path / "results"
    session = SimpleNamespace(close_all=Mock())
    params = SimpleNamespace(
        data=SimpleNamespace(name="case.txt", verbose=False),
        output=SimpleNamespace(
            use_default=False,
            directory=tmp_path / "custom-results",
            study_name="audit",
        ),
    )
    begin = Mock()
    results_directory = Mock(return_value=output)
    monkeypatch.setattr(
        single_context, "configuration_directory", lambda _path: tmp_path
    )
    monkeypatch.setattr(single_context, "load_config", lambda *_args: params)
    monkeypatch.setattr(
        single_context,
        "dataset_results_directory",
        results_directory,
    )
    begin.return_value = SimpleNamespace(working_directory=output)
    monkeypatch.setattr(single_context, "begin_staged_result_run", begin)
    monkeypatch.setattr(single_context.PlotSession, "start", lambda **_kwargs: session)
    monkeypatch.setattr(
        single_context,
        "_load_observations",
        Mock(side_effect=FileNotFoundError("missing observations")),
    )

    with pytest.raises(FileNotFoundError, match="missing observations"):
        single_context.prepare_context(tmp_path / "config.yaml", force_inline=False)

    begin.assert_not_called()
    results_directory.assert_called_once_with(
        "case.txt",
        use_default=False,
        directory=tmp_path / "custom-results",
        study_name="audit",
        create=False,
    )
    session.close_all.assert_called_once_with()


def test_failure_manifest_keeps_a_completed_simplex_before_mh_rejection(
    tmp_path, monkeypatch
) -> None:
    from pyages.calibration.methods.mh import MHConvergenceError

    context = _context(
        tmp_path,
        staged=True,
        run_simplex=True,
        run_metropolis_hastings=True,
    )
    error = MHConvergenceError("MH convergence gate rejected the chains")
    record_calibration_failure_state(
        error,
        CalibrationRunResults(
            (
                CalibrationMethodResult(
                    FORWARD_UNCERTAINTY_METHOD,
                    context.output_directory / FORWARD_UNCERTAINTY_METHOD,
                    "target",
                    samples=object(),
                ),
            )
        ),
    )
    preserve = Mock()
    monkeypatch.setattr(
        single_date, "prepare_context", lambda *_args, **_kwargs: context
    )
    monkeypatch.setattr(single_date, "reachable_concentrations", lambda _ctx: None)
    monkeypatch.setattr(single_date, "run_all_calibrations", Mock(side_effect=error))
    monkeypatch.setattr(single_date, "preserve_failure_result", preserve)

    with pytest.raises(MHConvergenceError):
        single_date.run_single_date(context.config_path)

    assert preserve.call_args.args == (context.result_run,)
    assert preserve.call_args.kwargs["details"]["calibrations"] == ["Simplex"]
    assert preserve.call_args.kwargs["details"]["calibrations_attempted"] == [
        "Metropolis_Hastings"
    ]
