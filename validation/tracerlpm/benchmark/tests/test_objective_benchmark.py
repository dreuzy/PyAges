# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from pyages import __version__
from validation.tracerlpm.benchmark.scripts.generate_inversion_pilot import (
    DEFAULT_CONFIG,
    expanded_cases,
    generate,
)
from validation.tracerlpm.benchmark.scripts.invert_pyages_pilot import invert
from validation.tracerlpm.benchmark.scripts.run_objective_benchmark import _run_one
from validation.tracerlpm.benchmark.scripts.summarize_paired_objectives import (
    paired_row,
    summarize,
    summarize_rows,
)


def _payload(
    *,
    observations: Path,
    results: Path,
    case_id: str,
    objective: str,
    optimizer: str,
) -> dict:
    config = yaml.safe_load(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    case = next(item for item in expanded_cases(config) if item["case_id"] == case_id)
    return {
        "case_id": case_id,
        "model": case["model"],
        "config_path": str(DEFAULT_CONFIG.resolve()),
        "observation_dir": str(observations.resolve()),
        "result_dir": str(results.resolve()),
        "objective_name": objective,
        "optimizer_name": optimizer,
        "resume": True,
    }


def test_objective_and_optimizer_reach_invert_lpm(monkeypatch, tmp_path: Path):
    observations = tmp_path / "observations"
    generate(output_dir=observations)
    captured = {}
    import validation.tracerlpm.benchmark.scripts.invert_pyages_pilot as module

    original = module.invert_lpm

    def capture(problem, **kwargs):
        captured.update(kwargs)
        return original(problem, **kwargs)

    monkeypatch.setattr(module, "invert_lpm", capture)
    result = invert(
        observation_dir=observations,
        result_dir=tmp_path / "results",
        case_ids={"inversion-emm-tau20-no-noise"},
        objective_name="relative_l1",
        optimizer_name="l-bfgs-b",
    )["cases"][0]

    assert captured["objective"].name == "relative_l1"
    assert captured["optimizer"] == "l-bfgs-b"
    assert result["objective_name"] == "relative_l1"
    assert result["optimizer"] == "l-bfgs-b"


def test_safe_resume_separates_branches_and_rejects_wrong_provenance(
    tmp_path: Path,
):
    observations = tmp_path / "observations"
    generate(output_dir=observations)
    case_id = "inversion-emm-tau20-no-noise"
    l1_dir, l2_dir = tmp_path / "relative_l1", tmp_path / "relative_l2"
    l1_payload = _payload(
        observations=observations,
        results=l1_dir,
        case_id=case_id,
        objective="relative_l1",
        optimizer="powell",
    )
    l2_payload = _payload(
        observations=observations,
        results=l2_dir,
        case_id=case_id,
        objective="relative_l2",
        optimizer="powell",
    )

    assert _run_one(l1_payload)["state"] == "completed"
    assert _run_one(l2_payload)["state"] == "completed"
    assert _run_one(l1_payload)["state"] == "reused"
    l1_path = l1_dir / case_id / "pyages-result.json"
    l2_path = l2_dir / case_id / "pyages-result.json"
    assert json.loads(l1_path.read_text(encoding="utf-8"))["objective_name"] == (
        "relative_l1"
    )
    assert json.loads(l2_path.read_text(encoding="utf-8"))["objective_name"] == (
        "relative_l2"
    )

    corrupted = json.loads(l1_path.read_text(encoding="utf-8"))
    corrupted["provenance"]["observation_sha256"] = "0" * 64
    l1_path.write_text(json.dumps(corrupted), encoding="utf-8")
    incompatible = _run_one(l1_payload)
    assert incompatible["state"] == "incompatible"
    assert "observation_sha256" in incompatible["mismatches"]
    assert (
        json.loads(l1_path.read_text(encoding="utf-8"))["provenance"][
            "observation_sha256"
        ]
        == "0" * 64
    )


def _fake_result(
    case: dict,
    *,
    objective: str,
    tau: float,
    secondary: float,
    success: bool = True,
) -> dict:
    parameter = "eta" if case["model"] == "EPM" else "DP"
    return {
        "case_id": case["case_id"],
        "objective_name": objective,
        "objective_value": 2.0 if objective == "relative_l1" else 1.5,
        "optimizer": "powell",
        "estimated_tau": tau,
        "estimated_parameters": {"tau": tau, parameter: secondary},
        "metrics": {
            "relative_l1": 2.0,
            "relative_l2_squared": 1.5,
            "chi_square": 3.0,
        },
        "optimizer_success": success,
        "optimizer_message": "ok" if success else "iteration limit",
        "optimizer_status": 0 if success else 2,
        "iterations": 4,
        "evaluations": 10,
        "runtime_seconds": 0.5,
        "best_attempt_index": 0,
        "attempt_count": 1,
        "attempts": [{"initial_parameters": {"tau": 5.0, parameter: secondary}}],
        "provenance": {
            "pyages_version": __version__,
            "observation_sha256": "a" * 64,
            "target_sha256": "b" * 64,
            "bounds_sha256": "c" * 64,
            "initializations_sha256": "d" * 64,
        },
    }


def test_paired_summary_handles_failure_tie_and_boundary_analytically():
    case = {
        "case_id": "synthetic",
        "model": "EPM",
        "true_parameters": {"tau": 20.0, "eta": 1.05},
        "bounds": {"tau": [0.1, 200.0], "eta": [1.01, 11.0]},
        "initial_values": [[5.0, 1.05]],
        "noise": {"relative_standard_deviation": 0.2, "seed": 401},
    }
    l1 = _fake_result(
        case,
        objective="relative_l1",
        tau=21.0,
        secondary=1.01,
        success=False,
    )
    l2 = _fake_result(
        case,
        objective="relative_l2",
        tau=19.0,
        secondary=1.09,
    )
    row = paired_row(case, l1, l2)
    summary = summarize_rows([row], [])

    assert row["l1_tau_absolute_error"] == pytest.approx(1.0)
    assert row["l2_tau_absolute_error"] == pytest.approx(1.0)
    assert row["l1_secondary_absolute_error"] == pytest.approx(0.04)
    assert row["l2_secondary_absolute_error"] == pytest.approx(0.04)
    assert row["l1_boundary_hit"]
    assert not row["l1_success"]
    assert summary["overall"]["success"] == {
        "relative_l1": 0,
        "relative_l2": 1,
    }
    assert summary["overall"]["wins_tau_absolute_error"]["tie"] == 1
    assert summary["overall"]["wins_secondary_absolute_error"]["tie"] == 1


def test_summary_writes_required_artifacts_for_one_exact_pair(tmp_path: Path):
    config_path = Path(
        "validation/tracerlpm/benchmark/configs/robustness-width-noise.yaml"
    )
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    case = expanded_cases(config)[0]
    case_file = tmp_path / "cases.json"
    case_file.write_text(json.dumps({"case_ids": [case["case_id"]]}), encoding="utf-8")
    l1_dir, l2_dir = tmp_path / "l1", tmp_path / "l2"
    for root, objective, tau in (
        (l1_dir, "relative_l1", 20.5),
        (l2_dir, "relative_l2", 19.5),
    ):
        result_dir = root / case["case_id"]
        result_dir.mkdir(parents=True)
        result = _fake_result(
            case,
            objective=objective,
            tau=tau,
            secondary=float(case["true_parameters"]["eta"]),
        )
        (result_dir / "pyages-result.json").write_text(
            json.dumps(result), encoding="utf-8"
        )
    output = tmp_path / "analysis"
    summary = summarize(
        relative_l1_dir=l1_dir,
        relative_l2_dir=l2_dir,
        output_dir=output,
        config_paths=(config_path,),
        case_file=case_file,
    )

    assert summary["pair_count"] == 1
    assert summary["issue_count"] == 0
    assert {
        "results-paired.csv",
        "summary.json",
        "summary.md",
        "campaign-manifest.json",
        "checksums.sha256",
        "failures-incompatible.json",
    } <= {path.name for path in output.iterdir()}
