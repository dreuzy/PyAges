# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Executable contracts for the synthetic binary-mixture recovery example."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from pyages.workflows.single_date import context as single_context
from pyages.workflows.single_date import runner as single_date
from pyages.workflows.single_date.config import load_config

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples" / "synthetic" / "mixture_recovery_single_date"
CONFIG = EXAMPLE / "mixture_recovery_single_date.yaml"


@pytest.fixture(autouse=True)
def _headless_matplotlib_backend(monkeypatch) -> None:
    """Keep the executable example independent of interactive plotting."""
    monkeypatch.setenv("MPLBACKEND", "Agg")


def test_mixture_recovery_assets_are_complete_and_consistent() -> None:
    """Keep the copyable parameter sheet, truth, and workflow synchronized."""
    params = load_config(EXAMPLE, CONFIG)
    truth = yaml.safe_load(
        (EXAMPLE / "data" / "ground_truth.yaml").read_text(encoding="utf-8")
    )
    parameter_document = yaml.safe_load(
        (EXAMPLE / "data_lpm" / "mixture" / "params.yaml").read_text(encoding="utf-8")
    )

    assert params.lpm.models == ["mixture"]
    assert params.lpm.directory == EXAMPLE / "data_lpm"
    assert params.run.deterministic_inversion is True
    assert params.run.metropolis_hastings is False
    assert params.run.simplex is False
    assert params.calibration.fixed_parameters == {
        "first__mu": 18.0,
        "second__mu": 24.0,
        "second__sigma": 6.0,
    }
    assert truth["parameters"]["weight"] == 0.35
    assert parameter_document["mixture"]["components"] == ["exp", "ig"]
    assert [item["name"] for item in parameter_document["parameters"]] == [
        "weight",
        "first__mu",
        "second__mu",
        "second__sigma",
    ]


def test_mixture_recovery_is_navigable_from_user_documentation() -> None:
    """Keep the runnable command visible from every relevant entry point."""
    command = (
        "pyages run examples/synthetic/mixture_recovery_single_date/"
        "mixture_recovery_single_date.yaml"
    )
    documents = [
        ROOT / "README.md",
        ROOT / "examples" / "README.md",
        ROOT / "docs" / "user-guide" / "calibration.md",
        ROOT / "docs" / "user-guide" / "configuration.md",
        ROOT / "docs" / "user-guide" / "running-examples.md",
    ]

    for document in documents:
        assert command in document.read_text(encoding="utf-8")

    examples_index = (ROOT / "docs" / "examples" / "index.md").read_text(
        encoding="utf-8"
    )
    assert "mixture-recovery" in examples_index
    assert (ROOT / "docs" / "examples" / "mixture-recovery.md").is_file()


def test_mixture_recovery_runs_end_to_end(tmp_path: Path, monkeypatch) -> None:
    """The maintained workflow must recover its known free mixture weight."""
    output = tmp_path / "mixture_recovery"
    monkeypatch.setattr(
        single_context,
        "dataset_results_directory",
        lambda _name, **_kwargs: output,
    )

    result_directory = single_date.run_single_date(CONFIG, force_inline=False)

    assert result_directory == output
    result = json.loads(
        (output / "Deterministic_Inversion" / "inversion_result.json").read_text(
            encoding="utf-8"
        )
    )
    assert result["success"] is True
    assert result["parameters"] == {"weight": pytest.approx(0.35, abs=1.0e-12)}
    assert result["fixed_parameters"] == {
        "first__mu": 18.0,
        "second__mu": 24.0,
        "second__sigma": 6.0,
    }
    assert result["objective_value"] == pytest.approx(0.0, abs=1.0e-20)

    manifest = json.loads((output / "result_manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "complete"
    assert manifest["details"]["lpm"] == "mixture"
    assert [
        component["model_name"]
        for component in manifest["details"]["lpm_provenance"]["components"]
    ] == ["exp", "ig"]
