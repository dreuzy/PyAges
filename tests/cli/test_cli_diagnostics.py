# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Behavioral tests for CLI discovery, diagnostics, and failure paths."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

import pyages.cli.commands.check as check_cmd
import pyages.cli.commands.run as run_cmd
import pyages.config.paths as config_paths
import pyages.lpm.checks as lpm_checks
import pyages.lpm.core.registry as registry
import pyages.lpm.factory as lpm_factory
import pyages.tracer.checks as tracer_checks
import pyages.tracer.registry as tracer_registry
import pyages.tracer.tracer_from_data as tracer_from_data
import pyages.workflows.single_date as single_date_workflow
import pyages.workflows.temporal as temporal_workflow
from pyages.cli.commands.list_cmd import list_group


def _config(tmp_path: Path, workflow: str = "single_date") -> Path:
    path = tmp_path / "config.yaml"
    data = "\n  file: observations.txt" if workflow == "temporal" else " {}"
    path.write_text(
        f"schema_version: 3\nworkflow:\n  kind: {workflow}\ndata:{data}\n",
        encoding="utf-8",
    )
    return path


def test_cli_lists_lpms_in_compact_and_verbose_modes(monkeypatch) -> None:
    class DescribedLpm:
        """Audited model description.

        Additional details are intentionally omitted from CLI output.
        """

    class UndocumentedLpm:
        __doc__ = None

    models = {"audit": DescribedLpm, "bare": UndocumentedLpm}
    monkeypatch.setattr(lpm_factory, "list_available_lpms", lambda: list(models))
    monkeypatch.setattr(
        registry,
        "get_lpm_definition",
        lambda name: SimpleNamespace(
            definition=SimpleNamespace(model_class=models[name])
        ),
    )
    runner = CliRunner()

    compact = runner.invoke(list_group, ["lpms"])
    verbose = runner.invoke(list_group, ["lpms", "--verbose"])

    assert compact.exit_code == 0
    assert "Available LPM models (2)" in compact.output
    assert "  - audit" in compact.output
    assert verbose.exit_code == 0
    assert "Audited model description." in verbose.output
    assert "No description" in verbose.output


def test_cli_lists_sorted_visible_tracers_with_verbose_metadata(
    tmp_path, monkeypatch
) -> None:
    for name in ["zeta", ".hidden", "alpha"]:
        (tmp_path / name).mkdir()

    class FakeTracer:
        def __init__(self, directory, name):
            assert directory == tmp_path
            self.unit = "TU" if name == "alpha" else "pptv"
            self.datemin = 1960.0
            self.datemax = 2020.0
            self.is_recommended_for_age_inference = name == "alpha"
            self.qualification = "qualified" if name == "alpha" else "illustrative"

    monkeypatch.setattr(config_paths, "DIRECTORY_TRACER_DATA", tmp_path)
    monkeypatch.setattr(tracer_from_data, "Tracer", FakeTracer)
    runner = CliRunner()

    compact = runner.invoke(list_group, ["tracers"])
    verbose = runner.invoke(list_group, ["tracers", "--all", "--verbose"])

    assert compact.exit_code == 0
    assert "  - alpha" in compact.output
    assert "  - zeta" not in compact.output
    assert "Hidden non-qualified built-ins: zeta" in compact.output
    assert ".hidden" not in compact.output
    assert verbose.exit_code == 0
    assert f"Location: {tmp_path}" in verbose.output
    assert "unit: TU" in verbose.output
    assert "range: 1960-2020" in verbose.output
    assert "qualification: illustrative" in verbose.output


@pytest.mark.parametrize(
    ("check_result", "exit_code", "message"),
    [
        (check_cmd.CheckResult(passed=5), 0, "All 5 checks passed"),
        (check_cmd.CheckResult(passed=3, failed=2), 1, "2/5 checks failed"),
    ],
)
def test_cli_check_reports_aggregate_status(
    check_result, exit_code, message, monkeypatch
) -> None:
    monkeypatch.setattr(check_cmd, "_run_checks", lambda verbose: check_result)

    result = CliRunner().invoke(check_cmd.check, ["--verbose"])

    assert result.exit_code == exit_code
    assert message in result.output


def test_cli_check_handles_missing_distribution_metadata(monkeypatch) -> None:
    def missing_distribution(_name):
        raise check_cmd.metadata.PackageNotFoundError("pyages")

    monkeypatch.setattr(check_cmd.metadata, "requires", missing_distribution)

    result = check_cmd._check_dependencies(verbose=False)

    assert result == check_cmd.CheckResult(failed=1)


def test_cli_check_handles_a_missing_dependency(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        check_cmd.metadata, "requires", lambda _name: ["missing-package>=1"]
    )

    def missing_version(_name):
        raise check_cmd.metadata.PackageNotFoundError("missing-package")

    monkeypatch.setattr(check_cmd.metadata, "version", missing_version)

    result = check_cmd._check_dependencies(verbose=True)

    assert result == check_cmd.CheckResult(failed=1)
    assert "missing-package not installed" in capsys.readouterr().out


def test_cli_check_filters_metadata_and_reports_dependency_versions(
    monkeypatch, capsys
) -> None:
    monkeypatch.setattr(
        check_cmd.metadata,
        "requires",
        lambda _name: [
            "valid-package>=2",
            "excluded-package; python_version < '2'",
            "not a valid requirement !!!",
        ],
    )
    monkeypatch.setattr(
        check_cmd.metadata,
        "version",
        lambda name: {"valid-package": "2.5"}[name],
    )

    result = check_cmd._check_dependencies(verbose=False)

    assert result == check_cmd.CheckResult(passed=1)
    assert "1 version constraints satisfied" in capsys.readouterr().out


def test_cli_check_reports_an_unsatisfied_dependency_version(
    monkeypatch, capsys
) -> None:
    monkeypatch.setattr(
        check_cmd.metadata, "requires", lambda _name: ["old-package>=2"]
    )
    monkeypatch.setattr(check_cmd.metadata, "version", lambda _name: "1.5")

    result = check_cmd._check_dependencies(verbose=True)

    assert result == check_cmd.CheckResult(failed=1)
    assert "does not satisfy >=2" in capsys.readouterr().out


def test_cli_check_registry_and_tracer_details(monkeypatch, tmp_path, capsys) -> None:
    (tmp_path / "cfc11").mkdir()
    monkeypatch.setattr(lpm_factory, "list_available_lpms", lambda: ["exp", "ig"])
    monkeypatch.setattr(config_paths, "DIRECTORY_TRACER_DATA", tmp_path)

    assert check_cmd._check_lpm_registry(verbose=True) == check_cmd.CheckResult(
        passed=1
    )
    assert check_cmd._check_tracers(verbose=True) == check_cmd.CheckResult(passed=1)
    output = capsys.readouterr().out
    assert "LPM registry: 2 models" in output
    assert "- exp" in output
    assert "Tracers: 1 found" in output
    assert "- cfc11" in output


def test_cli_check_registry_failure_is_reported(monkeypatch, capsys) -> None:
    def broken_registry():
        raise RuntimeError("registry unavailable")

    monkeypatch.setattr(lpm_factory, "list_available_lpms", broken_registry)

    result = check_cmd._check_lpm_registry(verbose=False)

    assert result == check_cmd.CheckResult(failed=1)
    assert "registry unavailable" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("kind", "status", "providers"),
    [
        ("lpm", "conflict", ("built-in", "plugin")),
        ("tracer", "invalid", ("broken-plugin",)),
    ],
)
def test_cli_check_reports_registry_catalog_problems(
    kind, status, providers, monkeypatch, capsys
) -> None:
    item = SimpleNamespace(status=status, name="ambiguous", providers=providers)
    if kind == "lpm":
        monkeypatch.setattr(lpm_factory, "list_available_lpms", lambda: ["exp"])
        monkeypatch.setattr(registry, "list_lpm_catalog", lambda: [item])
        result = check_cmd._check_lpm_registry(verbose=False)
    else:
        monkeypatch.setattr(tracer_registry, "list_available_tracers", lambda: ["h3"])
        monkeypatch.setattr(tracer_registry, "list_tracer_catalog", lambda: [item])
        result = check_cmd._check_tracers(verbose=False)

    assert result == check_cmd.CheckResult(failed=1)
    output = capsys.readouterr().out
    assert status in output
    assert "ambiguous" in output
    assert providers[0] in output


def test_cli_check_reports_tracer_registry_failure(monkeypatch, capsys) -> None:
    def broken_registry():
        raise RuntimeError("tracers unavailable")

    monkeypatch.setattr(tracer_registry, "list_available_tracers", broken_registry)

    result = check_cmd._check_tracers(verbose=False)

    assert result == check_cmd.CheckResult(failed=1)
    assert "tracers unavailable" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("subcommand", "checker_module", "failed", "warnings", "exit_code", "message"),
    [
        ("lpm", lpm_checks, False, 0, 0, "model satisfies"),
        ("lpm", lpm_checks, False, 1, 0, "model passed with 1"),
        ("lpm", lpm_checks, True, 0, 1, "model does not satisfy"),
        ("tracer", tracer_checks, False, 0, 0, "tracer satisfies"),
        ("tracer", tracer_checks, False, 1, 0, "tracer passed with 1"),
        ("tracer", tracer_checks, True, 0, 1, "tracer does not satisfy"),
    ],
)
def test_cli_resource_checks_render_findings_and_terminal_status(
    subcommand,
    checker_module,
    failed,
    warnings,
    exit_code,
    message,
    monkeypatch,
) -> None:
    report = SimpleNamespace(
        findings=[
            SimpleNamespace(check="contract", message="accepted", level="OK"),
            SimpleNamespace(check="scope", message="advisory", level="WARNING"),
            SimpleNamespace(check="reference", message="rejected", level="ERROR"),
        ],
        failed=failed,
        warnings=warnings,
    )
    monkeypatch.setattr(
        checker_module, f"check_{subcommand}", lambda *_args, **_kw: report
    )

    result = CliRunner().invoke(check_cmd.check, [subcommand, "sample"])

    assert result.exit_code == exit_code
    assert "contract: accepted" in result.output
    assert "scope: advisory" in result.output
    assert "reference: rejected" in result.output
    assert message in result.output


def test_cli_run_rejects_non_positive_mh_steps(tmp_path) -> None:
    result = CliRunner().invoke(
        run_cmd.run,
        [str(_config(tmp_path)), "--mh-nsteps", "0"],
    )

    assert result.exit_code == 1
    assert "Invalid CLI arguments" in result.output
    assert "mh_nsteps must be > 0" in result.output


@pytest.mark.parametrize(
    ("workflow", "mode_args", "warning"),
    [
        ("temporal", ["--data-name", "ignored.txt"], "single-date only"),
        ("single_date", ["--data-file", "ignored.txt"], "temporal only"),
    ],
)
def test_cli_run_warns_about_mode_specific_overrides(
    tmp_path, workflow, mode_args, warning, monkeypatch
) -> None:
    monkeypatch.setattr(run_cmd, "_run_workflow", lambda *_args, **_kwargs: None)

    result = CliRunner().invoke(
        run_cmd.run,
        [str(_config(tmp_path, workflow)), *mode_args],
    )

    assert result.exit_code == 0
    assert warning in result.output


def test_cli_run_removes_temporary_override_after_dispatch_failure(
    tmp_path, monkeypatch
) -> None:
    dispatched = {}

    def fail(workflow, config, *, inline, verbose):
        del workflow, inline, verbose
        dispatched["config"] = Path(config)
        raise RuntimeError("workflow failed")

    monkeypatch.setattr(run_cmd, "_run_workflow", fail)

    result = CliRunner().invoke(
        run_cmd.run,
        [str(_config(tmp_path)), "--lpm", "exp"],
    )

    assert result.exit_code == 1
    assert isinstance(result.exception, RuntimeError)
    assert dispatched["config"] != tmp_path / "config.yaml"
    assert not dispatched["config"].exists()


def test_cli_workflow_dispatch_translates_runtime_errors(
    tmp_path, monkeypatch, capsys
) -> None:
    config = _config(tmp_path)

    def fail_single(*_args, **_kwargs):
        raise RuntimeError("single failure")

    def fail_temporal(*_args, **_kwargs):
        raise RuntimeError("temporal failure")

    monkeypatch.setattr(single_date_workflow, "run_single_date", fail_single)
    with pytest.raises(SystemExit) as single_exit:
        run_cmd._run_workflow("single_date", config, inline=False, verbose=False)
    assert single_exit.value.code == 1

    monkeypatch.setattr(temporal_workflow, "run_temporal", fail_temporal)
    with pytest.raises(SystemExit) as temporal_exit:
        run_cmd._run_workflow("temporal", config, inline=False, verbose=False)
    assert temporal_exit.value.code == 1

    output = capsys.readouterr().out
    assert "Error running single_date workflow: single failure" in output
    assert "Error running temporal workflow: temporal failure" in output


@pytest.mark.parametrize(
    ("workflow", "workflow_module", "workflow_name", "error_heading"),
    [
        (
            "single_date",
            single_date_workflow,
            "run_single_date",
            "Error running single_date workflow",
        ),
        (
            "temporal",
            temporal_workflow,
            "run_temporal",
            "Error running temporal workflow",
        ),
    ],
)
def test_cli_run_prints_preserved_evidence_note_once_without_verbose(
    tmp_path,
    monkeypatch,
    workflow,
    workflow_module,
    workflow_name,
    error_heading,
) -> None:
    evidence = tmp_path / "preserved-results"
    note = f"Preserved result evidence: {evidence}"

    def fail(*_args, **_kwargs):
        error = RuntimeError("convergence gate rejected the chains")
        error.add_note(note)
        raise error

    monkeypatch.setattr(workflow_module, workflow_name, fail)

    result = CliRunner().invoke(run_cmd.run, [str(_config(tmp_path, workflow))])

    assert result.exit_code == 1
    assert f"{error_heading}: convergence gate rejected the chains" in result.output
    assert result.output.count(note) == 1


def test_cli_run_reports_returned_result_paths(tmp_path, monkeypatch) -> None:
    config = _config(tmp_path)
    single_output = tmp_path / "single-results"
    temporal_output = tmp_path / "temporal-results"
    monkeypatch.setattr(
        single_date_workflow,
        "run_single_date",
        lambda *_args, **_kwargs: single_output,
    )
    monkeypatch.setattr(
        temporal_workflow,
        "run_temporal",
        lambda *_args, **_kwargs: temporal_output,
    )

    runner = CliRunner()
    single = runner.invoke(run_cmd.run, [str(config)])
    temporal_config = tmp_path / "temporal.yaml"
    temporal_config.write_text(
        "schema_version: 3\nworkflow:\n  kind: temporal\ndata:\n  file: data.txt\n",
        encoding="utf-8",
    )
    temporal = runner.invoke(run_cmd.run, [str(temporal_config)])

    assert single.exit_code == 0
    assert f"Results written to: {single_output}" in single.output
    assert temporal.exit_code == 0
    assert f"Results written to: {temporal_output}" in temporal.output


def test_apply_overrides_reports_when_nothing_changes() -> None:
    result = run_cmd._apply_overrides(
        {},
        "single_date",
        SimpleNamespace(
            lpm=None,
            mh_nsteps=None,
            deterministic_inversion=False,
            objective_loss=None,
            objective_scale=None,
            data_name=None,
            data_dir=None,
            data_file=None,
        ),
    )

    assert result is False
