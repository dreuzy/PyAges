# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Artifact inventory, cryptographic integrity, and run provenance.

The manifest is written only after every expected report, table, and figure
exists.  It captures the validated configuration, Git identity and dirty-state
summary, Python/platform and numerical-library versions, SHA-256 digests of
the executable code and scientific inputs, and both hashes and byte sizes of
all generated artifacts.  Paths are repository-relative where applicable.

Git queries are best-effort so an exported source tree can still produce an
honest manifest marked ``unavailable``.  Missing required artifacts are not
best-effort: finalization fails rather than publishing incomplete evidence.
``manifest.json`` itself is intentionally not included in its own artifact
hash inventory.
"""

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
    "analytical_sweep.csv",
    "cfc11_sweep.csv",
    "cfc11_time_curve.csv",
    "cfc11_time_curve_summary.csv",
    "regularity_summary.csv",
    "timing_summary.csv",
    "adaptive_tolerance_timings.csv",
    "pyages_hot_path_audit.csv",
    "simpson_convergence.csv",
    "simpson_requirements.csv",
    "simpson_cost_probe.csv",
    "same_tolerance_costs.csv",
    "summary.json",
    "figures/figure1_affine_regular_grid_aliasing.pdf",
    "figures/figure1_affine_regular_grid_aliasing.png",
    "figures/figure1a_affine_concentration_aliasing.pdf",
    "figures/figure1a_affine_concentration_aliasing.png",
    "figures/figure1b_affine_grid_phase.pdf",
    "figures/figure1b_affine_grid_phase.png",
    "figures/figure1c_affine_width_sensitivity.pdf",
    "figures/figure1c_affine_width_sensitivity.png",
    "figures/figure2_cfc11_prediction_regularity.pdf",
    "figures/figure2_cfc11_prediction_regularity.png",
    "figures/figure2a_cfc11_concentration_aliasing.pdf",
    "figures/figure2a_cfc11_concentration_aliasing.png",
    "figures/figure2b_cfc11_residual_regularity.pdf",
    "figures/figure2b_cfc11_residual_regularity.png",
    "figures/figure2c_cfc11_accuracy_envelope.pdf",
    "figures/figure2c_cfc11_accuracy_envelope.png",
    "figures/figure3_repeated_evaluation_cost.pdf",
    "figures/figure3_repeated_evaluation_cost.png",
    "figures/figure3a_repeated_evaluation_cost.pdf",
    "figures/figure3a_repeated_evaluation_cost.png",
    "figures/figure3b_relative_evaluation_cost.pdf",
    "figures/figure3b_relative_evaluation_cost.png",
    "figures/figure4_simpson_resolution_requirement.pdf",
    "figures/figure4_simpson_resolution_requirement.png",
    "figures/figure5_cfc11_time_curve_aliasing.pdf",
    "figures/figure5_cfc11_time_curve_aliasing.png",
    "figures/figure6_same_tolerance_speed_ratio.pdf",
    "figures/figure6_same_tolerance_speed_ratio.png",
)

# Provenance, artifact orchestration, and command-line interface


def _sha256(path: Path) -> str:
    """Return a hexadecimal SHA-256 digest for provenance records."""

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_value(*args: str) -> str:
    """Return one best-effort Git value without making repository changes."""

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


def write_manifest(output: Path, config: ExperimentConfig) -> None:
    """Validate the artifact set and write ``manifest.json``.

    ``output`` must already contain every path in
    :data:`EXPECTED_ARTIFACT_PATHS`.  The manifest uses schema version 2 and
    records the exact ``config`` object supplied to the computation.  A
    :class:`RuntimeError` lists any missing artifact; filesystem and hashing
    errors are propagated because a partial provenance record must not be
    mistaken for complete evidence.
    """

    implementation = Path(__file__).resolve().parent
    code_paths = (
        ROOT
        / "scripts"
        / "qualification"
        / "benchmark_shifted_exponential_discretization.py",
        *sorted(implementation.glob("*.py")),
        ROOT / "scripts" / "common" / "publication_plotting.py",
    )
    inputs = [
        ROOT / "data_core" / "data_tracer" / "cfc11" / "cfc11.yaml",
        ROOT / "data_core" / "data_tracer" / "cfc11" / "recharge.csv",
        ROOT / "data_core" / "data_lpm" / "exp_shifted" / "params.yaml",
    ]
    artifact_paths = {
        relative: output / relative for relative in EXPECTED_ARTIFACT_PATHS
    }
    missing = [
        relative for relative, path in artifact_paths.items() if not path.is_file()
    ]
    if missing:
        raise RuntimeError(
            "cannot finalize shifted-discretization evidence; missing artifacts: "
            + ", ".join(missing)
        )
    manifest = {
        "schema_version": 2,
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
            for path in inputs
            if path.is_file()
        },
        "artifacts": list(EXPECTED_ARTIFACT_PATHS),
        "artifacts_sha256": {
            relative: _sha256(path) for relative, path in artifact_paths.items()
        },
        "artifact_bytes": {
            relative: path.stat().st_size for relative, path in artifact_paths.items()
        },
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
