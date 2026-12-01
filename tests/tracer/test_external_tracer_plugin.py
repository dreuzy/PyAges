# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Generate, install, discover, and check a standalone tracer plugin."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from click.testing import CliRunner

from pyages.cli.commands.new import new_group

ROOT = Path(__file__).resolve().parents[2]
MAINTAINED_EXAMPLE = ROOT / "examples" / "templates" / "external_tracer_plugin"


def _run(command: list[str], *, cwd: Path, env: dict[str, str]) -> str:
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout
    return completed.stdout


def test_generated_tracer_plugin_is_installable(tmp_path: Path) -> None:
    name = "external_generated"
    project = tmp_path / "plugin"
    result = CliRunner().invoke(
        new_group,
        ["tracer", name, "--layout", "plugin", "--output", str(project)],
    )
    assert result.exit_code == 0, result.output

    installed = tmp_path / "site-packages"
    base_env = os.environ.copy()
    _run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--no-index",
            "--no-deps",
            "--no-build-isolation",
            "--target",
            str(installed),
            str(project),
        ],
        cwd=tmp_path,
        env=base_env,
    )
    env = dict(base_env)
    env["PYTHONPATH"] = os.pathsep.join(
        path for path in (str(installed), str(ROOT)) if path
    )
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    listing = _run(
        [sys.executable, "-m", "pyages.cli.main", "list", "tracers"],
        cwd=tmp_path,
        env=env,
    )
    assert name in listing
    check = _run(
        [sys.executable, "-m", "pyages.cli.main", "check", "tracer", name],
        cwd=tmp_path,
        env=env,
    )
    assert "scientific status: illustrative" in check
    assert "passed with 1 advisory check" in check
    probe = _run(
        [
            sys.executable,
            "-c",
            (
                "from pyages.tracer import build_tracer; "
                "from pyages.convolution import ConvolutionTracers; "
                f"tracer = build_tracer('{name}'); "
                "assert tracer.provenance is not None; "
                "assert tracer.provenance.origin == 'plugin'; "
                f"group = ConvolutionTracers(['{name}'], date=2010); "
                f"assert group.tracer_names() == ['{name}']; "
                "print(tracer.provenance.provider_distribution)"
            ),
        ],
        cwd=tmp_path,
        env=env,
    )
    assert "pyages-tracer-external-generated" in probe.lower()

    own_tests = _run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=project,
        env=env,
    )
    assert "1 passed" in own_tests

    observations = tmp_path / "observations.tsv"
    observations.write_text(
        f"element\tconcentration\terror\tunit\tdate\n{name}\t0.5\t0.1\tpptv\t2010\n",
        encoding="utf-8",
    )
    output_root = tmp_path / "workflow-output"
    config = tmp_path / "workflow.yaml"
    config.write_text(
        yaml.safe_dump(
            {
                "schema_version": 3,
                "workflow": {"kind": "single_date"},
                "data": {
                    "name": observations.name,
                    "year": 2010,
                    "data_dir": str(tmp_path),
                    "verbose": False,
                    "missing_error_rel": 0.01,
                },
                "lpm": {"models": ["exp"]},
                "run": {
                    "reachable_concentrations": True,
                    "objective_function": False,
                    "deterministic_inversion": False,
                    "metropolis_hastings": False,
                    "simplex": False,
                },
                "output": {
                    "use_default": False,
                    "directory": str(output_root),
                    "study_name": "external-tracer-audit",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    workflow_env = dict(env)
    workflow_env["MPLBACKEND"] = "Agg"
    _run(
        [sys.executable, "-m", "pyages.cli.main", "run", str(config)],
        cwd=tmp_path,
        env=workflow_env,
    )
    manifests = tuple(output_root.rglob("result_manifest.json"))
    assert len(manifests) == 1
    manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
    provenance = manifest["details"]["tracer_provenance"][0]
    definition_file = (
        project
        / "src"
        / "pyages_tracer_external_generated"
        / "data_tracer"
        / name
        / f"{name}.yaml"
    )
    assert provenance["provider_distribution"] == ("pyages-tracer-external-generated")
    assert (
        provenance["definition_sha256"]
        == hashlib.sha256(definition_file.read_bytes()).hexdigest()
    )
    assert str(project) not in json.dumps(provenance)


def test_maintained_tracer_example_runs_its_shipped_workflow(
    tmp_path: Path,
) -> None:
    """Keep the documented example valid across the installed boundary."""
    project = tmp_path / "plugin"
    shutil.copytree(
        MAINTAINED_EXAMPLE,
        project,
        ignore=shutil.ignore_patterns(".*", "__pycache__", "results"),
    )
    installed = tmp_path / "site-packages"
    base_env = os.environ.copy()
    _run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--no-index",
            "--no-deps",
            "--no-build-isolation",
            "--target",
            str(installed),
            str(project),
        ],
        cwd=tmp_path,
        env=base_env,
    )
    env = dict(base_env)
    env["PYTHONPATH"] = os.pathsep.join((str(installed), str(ROOT)))
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["MPLBACKEND"] = "Agg"

    listing = _run(
        [sys.executable, "-m", "pyages.cli.main", "list", "tracers"],
        cwd=tmp_path,
        env=env,
    )
    assert "example_tracer" in listing
    check = _run(
        [
            sys.executable,
            "-m",
            "pyages.cli.main",
            "check",
            "tracer",
            "example_tracer",
        ],
        cwd=tmp_path,
        env=env,
    )
    assert "satisfies the PyAges integration contract" in check
    own_tests = _run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=project,
        env=env,
    )
    assert "1 passed" in own_tests

    _run(
        [
            sys.executable,
            "-m",
            "pyages.cli.main",
            "run",
            str(project / "examples" / "smoke.yaml"),
        ],
        cwd=tmp_path,
        env=env,
    )
    manifests = tuple((project / "examples" / "results").rglob("result_manifest.json"))
    assert len(manifests) == 1
    manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
    provenance = manifest["details"]["tracer_provenance"]
    assert len(provenance) == 1
    assert provenance[0]["tracer_name"] == "example_tracer"
    assert provenance[0]["origin"] == "plugin"
    assert provenance[0]["provider_distribution"] == "pyages-tracer-example"
    assert str(project) not in json.dumps(provenance)

    _run(
        [
            sys.executable,
            "-m",
            "pyages.cli.main",
            "run",
            str(project / "examples" / "temporal-smoke.yaml"),
        ],
        cwd=tmp_path,
        env=env,
    )
    temporal_manifests = tuple(
        (project / "examples" / "tr").rglob("result_manifest.json")
    )
    assert len(temporal_manifests) == 1
    temporal_manifest = json.loads(temporal_manifests[0].read_text(encoding="utf-8"))
    assert temporal_manifest["details"]["calibrations"] == ["Deterministic_Inversion"]
    temporal_provenance = temporal_manifest["details"]["tracer_provenance"]
    assert len(temporal_provenance) == 1
    assert temporal_provenance[0]["tracer_name"] == "example_tracer"
    assert temporal_provenance[0]["origin"] == "plugin"
    assert temporal_provenance[0]["provider_distribution"] == ("pyages-tracer-example")
    assert str(project) not in json.dumps(temporal_provenance)
