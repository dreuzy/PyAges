# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Keep the external-tracer guide and maintained package mutually usable."""

from __future__ import annotations

import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_external_tracer_guide_covers_first_run_and_advanced_cases() -> None:
    guide = (ROOT / "docs/user-guide/external-tracers.md").read_text(encoding="utf-8")

    assert "## 1. Generate a starter" in guide
    assert "--layout plugin --with-decay" in guide
    assert "--layout plugin --no-chronicle" in guide
    assert "pyages run examples/smoke.yaml" in guide
    assert 'python -m pip install -e ".[test]"' in guide
    assert "The same rule applies to both workflow kinds" in guide
    assert '[project.entry-points."pyages.tracers"]' in guide
    assert '"tracer_north"' in guide and '"tracer_south"' in guide
    assert "## Troubleshooting" in guide
    assert "does not establish" in guide


def test_maintained_example_has_complete_metadata_and_runnable_smoke_config() -> None:
    project = ROOT / "examples/templates/external_tracer_plugin"
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    package = metadata["project"]

    assert package["authors"]
    assert set(package["urls"]) == {"Documentation", "Source"}
    assert package["entry-points"]["pyages.tracers"] == {
        "example_tracer": "pyages_tracer_example.definition:definition"
    }
    assert metadata["tool"]["setuptools"]["package-data"]["pyages_tracer_example"] == [
        "data_tracer/*/*.yaml",
        "data_tracer/*/*.csv",
    ]
    assert package["optional-dependencies"]["test"] == ["pytest>=9,<10"]

    smoke = yaml.safe_load(
        (project / "examples/smoke.yaml").read_text(encoding="utf-8")
    )
    assert smoke["workflow"]["kind"] == "single_date"
    assert smoke["run"]["reachable_concentrations"] is True
    assert "tracers" not in smoke
    assert (project / "examples/observations.tsv").is_file()
    temporal = yaml.safe_load(
        (project / "examples/temporal-smoke.yaml").read_text(encoding="utf-8")
    )
    assert temporal["workflow"] == {"kind": "temporal", "mode": "span"}
    assert temporal["run"]["deterministic_inversion"] is True
    assert (project / "examples/temporal.tsv").is_file()
    assert (project / "LICENSE").is_file()
    assert (project / "DATA_PROVENANCE.md").is_file()
    readme = (project / "README.md").read_text(encoding="utf-8")
    assert "## Read the files in this order" in readme
    assert "pyages run examples/smoke.yaml" in readme
    assert "pyages run examples/temporal-smoke.yaml" in readme
