# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Artifact integrity and run provenance for the regime study."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy

from .config import ExperimentConfig

ROOT = Path(__file__).resolve().parents[3]

EXPECTED_ARTIFACT_PATHS = (
    "REPORT.md",
    "case_catalog.csv",
    "accuracy_validation.csv",
    "fixed_grid_convergence.csv",
    "fixed_grid_requirements.csv",
    "timing_summary.csv",
    "gain_classification.csv",
    "summary.json",
    "figures/figure1_distribution_width_and_grid_requirement.pdf",
    "figures/figure1_distribution_width_and_grid_requirement.png",
    "figures/figure2_repeated_cost_regimes.pdf",
    "figures/figure2_repeated_cost_regimes.png",
    "figures/figure3_gain_range_by_distribution.pdf",
    "figures/figure3_gain_range_by_distribution.png",
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_value(*args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unavailable"


def write_manifest(output: Path, config: ExperimentConfig, models: set[str]) -> None:
    """Hash the complete evidence set and the exact code and data inputs."""

    implementation = Path(__file__).resolve().parent
    code_paths = (
        ROOT / "scripts" / "qualification" / "benchmark_lpm_integration_regimes.py",
        *sorted(implementation.glob("*.py")),
        ROOT / "scripts" / "common" / "publication_plotting.py",
    )
    input_paths = [
        ROOT / "data_core" / "data_tracer" / "cfc11" / "cfc11.yaml",
        ROOT / "data_core" / "data_tracer" / "cfc11" / "recharge.csv",
        *(
            ROOT / "data_core" / "data_lpm" / model / "params.yaml"
            for model in sorted(models)
        ),
    ]
    artifacts = {relative: output / relative for relative in EXPECTED_ARTIFACT_PATHS}
    missing = [relative for relative, path in artifacts.items() if not path.is_file()]
    if missing:
        raise RuntimeError(
            "cannot finalize integration-regime evidence; missing artifacts: "
            + ", ".join(missing)
        )
    manifest = {
        "schema_version": 1,
        "created_local": pd.Timestamp.now(tz="Europe/Paris").isoformat(),
        "config": asdict(config),
        "git": {
            "head": _git_value("rev-parse", "HEAD"),
            "status_short": _git_value("status", "--short"),
        },
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "code": {
            path.relative_to(ROOT).as_posix(): _sha256(path) for path in code_paths
        },
        "inputs": {
            path.relative_to(ROOT).as_posix(): _sha256(path)
            for path in input_paths
            if path.is_file()
        },
        "artifacts": list(EXPECTED_ARTIFACT_PATHS),
        "artifacts_sha256": {
            relative: _sha256(path) for relative, path in artifacts.items()
        },
        "artifact_bytes": {
            relative: path.stat().st_size for relative, path in artifacts.items()
        },
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
