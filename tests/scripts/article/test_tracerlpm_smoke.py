# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import json
import subprocess

import pytest
import yaml

from scripts.article import smoke_tracerlpm_runtime


def _run_smoke(tmp_path, monkeypatch, *, exact_match: bool | None, runs: int = 1):
    output = tmp_path / "smoke"
    config = tmp_path / "runner-config.yaml"
    config.write_text(
        yaml.safe_dump(
            {
                "workbook_sha256": "A" * 64,
                "xll_sha256": "B" * 64,
            }
        ),
        encoding="utf-8",
    )
    cases = tmp_path / "cases.yaml"
    cases.write_text("- case_id: smoke\n", encoding="utf-8")
    runner = tmp_path / "runner.ps1"
    runner.write_text("# test runner\n", encoding="utf-8")

    monkeypatch.setattr(smoke_tracerlpm_runtime, "SMOKE_CASES", cases)
    monkeypatch.setattr(smoke_tracerlpm_runtime, "RUNNER", runner)
    monkeypatch.setattr(
        smoke_tracerlpm_runtime, "_validate_local_config", lambda _: None
    )
    monkeypatch.setattr(smoke_tracerlpm_runtime, "_ensure_runner", lambda: None)
    monkeypatch.setattr(
        smoke_tracerlpm_runtime,
        "_runner_config",
        lambda source, _output: source,
    )

    attempts = 0

    def fake_run(*_args, **_kwargs):
        nonlocal attempts
        attempts += 1
        result_root = output / "output" / "robustness-study"
        result_root.mkdir(parents=True, exist_ok=True)
        (result_root / f"case-{attempts}.json").write_text(
            json.dumps(
                {
                    "caseId": "four-tracer-pfm-emm-smoke",
                    "status": "success",
                    "qualification": {"status": "not_qualified"},
                    "exactHashComparison": {"matches": exact_match},
                    "model1PointCount": 61,
                    "model2PointCount": 61,
                    "model1Sha256": "C" * 64,
                    "model2Sha256": "D" * 64,
                    "workbookSha256": "A" * 64,
                    "xllSha256": "B" * 64,
                }
            ),
            encoding="utf-8",
        )
        return subprocess.CompletedProcess([], 0, stdout="success\n", stderr="")

    monkeypatch.setattr(smoke_tracerlpm_runtime.subprocess, "run", fake_run)
    contract = {}
    for _ in range(runs):
        contract = smoke_tracerlpm_runtime.run(output, config)
    return output, contract


def test_smoke_contract_requires_and_records_exact_model_hashes(
    tmp_path, monkeypatch
) -> None:
    output, contract = _run_smoke(tmp_path, monkeypatch, exact_match=True)

    assert contract["status"] == "valid"
    assert contract["case_result"] == {
        "case_id": "four-tracer-pfm-emm-smoke",
        "status": "success",
        "qualification": "not_qualified",
        "exact_hashes_match": True,
        "model1_points": 61,
        "model2_points": 61,
        "model1_sha256": "C" * 64,
        "model2_sha256": "D" * 64,
    }
    assert (output / "smoke_contract.json").is_file()


def test_smoke_rejects_a_disabled_exact_hash_comparison(tmp_path, monkeypatch) -> None:
    with pytest.raises(RuntimeError, match="expected hash-locked result"):
        _run_smoke(tmp_path, monkeypatch, exact_match=None)


def test_smoke_ignores_json_results_from_an_earlier_attempt(
    tmp_path, monkeypatch
) -> None:
    _, contract = _run_smoke(tmp_path, monkeypatch, exact_match=True, runs=2)

    assert [item["path"] for item in contract["result_files"]] == [
        "output/robustness-study/case-2.json"
    ]
