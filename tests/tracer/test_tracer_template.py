# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Usability contracts for the external-tracer project generator."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from pyages.cli.commands.new import new_group
from pyages.tracer.checks import check_tracer


def test_tracer_help_distinguishes_source_and_plugin_destinations() -> None:
    result = CliRunner().invoke(new_group, ["tracer", "--help"])

    assert result.exit_code == 0, result.output
    normalized_help = " ".join(result.output.split())
    assert "Tracer root for source layout" in normalized_help
    assert "complete project destination for plugin layout" in normalized_help
    assert "source: data_core/data_tracer/<name>/<name>.yaml" in normalized_help
    assert "plugin: pyproject.toml, packaged data, README, tests and examples" in (
        normalized_help
    )


@pytest.mark.parametrize(
    ("name", "option", "expects_chronicle", "expects_decay"),
    (
        ("radioactive_demo", "--with-decay", True, True),
        ("constant_demo", "--no-chronicle", False, False),
    ),
)
def test_plugin_variants_generate_checked_data_and_guidance(
    tmp_path: Path,
    name: str,
    option: str,
    expects_chronicle: bool,
    expects_decay: bool,
) -> None:
    project = tmp_path / name
    result = CliRunner().invoke(
        new_group,
        ["tracer", name, "--layout", "plugin", option, "--output", str(project)],
    )
    assert result.exit_code == 0, result.output

    module_name = f"pyages_tracer_{name}"
    tracer_root = project / "src" / module_name / "data_tracer"
    tracer_directory = tracer_root / name
    definition = yaml.safe_load(
        (tracer_directory / f"{name}.yaml").read_text(encoding="utf-8")
    )
    assert definition["recharge"] is expects_chronicle
    assert (tracer_directory / "recharge.csv").is_file() is expects_chronicle
    assert ("half_life" in definition) is expects_decay
    assert not check_tracer(name, directory=tracer_root).failed

    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    assert metadata["project"]["authors"] == [{"name": "Replace with your name"}]
    assert metadata["project"]["optional-dependencies"]["test"] == ["pytest>=9,<10"]
    assert set(metadata["project"]["urls"]) == {"Documentation", "Source"}
    assert metadata["project"]["entry-points"]["pyages.tracers"][name]
    assert (project / "examples" / "observations.tsv").is_file()
    assert (project / "examples" / "smoke.yaml").is_file()
    assert (project / "LICENSE").is_file()
    assert "Original data source" in (project / "DATA_PROVENANCE.md").read_text(
        encoding="utf-8"
    )
    provider_test = (project / "tests" / "test_tracer.py").read_text(encoding="utf-8")
    assert "get_concentration" in provider_test
    assert "assert_allclose" in provider_test
    smoke = yaml.safe_load(
        (project / "examples" / "smoke.yaml").read_text(encoding="utf-8")
    )
    assert smoke["run"]["reachable_concentrations"] is True
    readme = (project / "README.md").read_text(encoding="utf-8")
    assert "## Read the files in this order" in readme
    assert 'python -m pip install -e ".[test]"' in readme
    assert "pyages run examples/smoke.yaml" in readme


def test_plugin_install_hint_quotes_destinations_with_spaces(tmp_path: Path) -> None:
    project = tmp_path / "provider with spaces"
    result = CliRunner().invoke(
        new_group,
        ["tracer", "space_demo", "--layout", "plugin", "--output", str(project)],
    )

    assert result.exit_code == 0, result.output
    assert f'python -m pip install -e "{project}[test]"' in result.output
