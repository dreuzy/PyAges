# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Exercise Excel, macros, ActiveX and the exact TracerLPM XLL before a campaign."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

import yaml

from scripts.article.run_tracerlpm_article_campaign import (
    ROOT,
    RUNNER,
    _ensure_runner,
    _runner_config,
    _sha256,
    _validate_local_config,
)
from scripts.common.io import write_json_atomic

SMOKE_CASES = ROOT / "validation/tracerlpm/samples/cases-four-tracer.yaml"


def run(output: Path, config: Path) -> dict[str, Any]:
    """Run the qualified one-case four-tracer baseline in an isolated directory."""
    output = output.resolve()
    config = config.resolve()
    output.mkdir(parents=True, exist_ok=True)
    _validate_local_config(config)
    _ensure_runner()
    local_config = _runner_config(config, output)
    command = [str(RUNNER), "--config", str(local_config), "--cases", str(SMOKE_CASES)]
    result_root = output / "output" / "robustness-study"
    previous_results = {
        path.resolve() for path in result_root.rglob("*.json") if path.is_file()
    }
    completed = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    (output / "runner.log").write_text(
        completed.stdout + completed.stderr,
        encoding="utf-8",
        newline="\n",
    )
    if completed.returncode:
        raise RuntimeError(
            f"TracerLPM functional smoke failed; inspect {output / 'runner.log'}"
        )
    results = sorted(
        path
        for path in result_root.rglob("*.json")
        if path.is_file() and path.resolve() not in previous_results
    )
    if not results:
        raise FileNotFoundError(
            f"TracerLPM smoke returned success without a JSON result in {result_root}"
        )
    payload = yaml.safe_load(config.read_text(encoding="utf-8"))
    case_payloads = []
    for path in results:
        candidate = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(candidate, dict) and candidate.get("caseId"):
            case_payloads.append(candidate)
    if len(case_payloads) != 1:
        raise RuntimeError(
            "TracerLPM smoke must produce exactly one case result; found "
            f"{len(case_payloads)}"
        )
    case_result = case_payloads[0]
    qualification = case_result.get("qualification")
    qualification_status = (
        qualification.get("status") if isinstance(qualification, dict) else None
    )
    exact_comparison = case_result.get("exactHashComparison")
    exact_hashes_match = (
        exact_comparison.get("matches") if isinstance(exact_comparison, dict) else None
    )
    expected_workbook = str(payload["workbook_sha256"]).upper()
    expected_xll = str(payload["xll_sha256"]).upper()
    if (
        case_result.get("status") != "success"
        or exact_hashes_match is not True
        or int(case_result.get("model1PointCount", 0)) <= 0
        or int(case_result.get("model2PointCount", 0)) <= 0
        or str(case_result.get("workbookSha256", "")).upper() != expected_workbook
        or str(case_result.get("xllSha256", "")).upper() != expected_xll
    ):
        raise RuntimeError(
            "TracerLPM smoke completed without the expected hash-locked result; "
            f"inspect {output / 'runner.log'}"
        )
    contract = {
        "schema_version": 1,
        "status": "valid",
        "purpose": "functional Excel/TracerLPM technical baseline before long stages",
        "capabilities_exercised": [
            "Excel desktop COM automation",
            "macro-enabled workbook",
            "ActiveX workbook controls",
            "exact 64-bit TracerLPM XLL registration",
            "forward-model technical baseline hashes",
        ],
        "solver_note": (
            "Solver is loaded by the same runner during inversion stages; this "
            "one-case forward smoke does not execute a Solver optimization"
        ),
        "workbook_sha256": expected_workbook,
        "xll_sha256": expected_xll,
        "cases_sha256": _sha256(SMOKE_CASES),
        "runner_sha256": _sha256(RUNNER),
        "case_result": {
            "case_id": case_result["caseId"],
            "status": case_result["status"],
            "qualification": qualification_status,
            "exact_hashes_match": exact_hashes_match,
            "model1_points": case_result["model1PointCount"],
            "model2_points": case_result["model2PointCount"],
            "model1_sha256": case_result["model1Sha256"],
            "model2_sha256": case_result["model2Sha256"],
        },
        "result_files": [
            {
                "path": path.relative_to(output).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": _sha256(path),
            }
            for path in results
        ],
    }
    write_json_atomic(output / "smoke_contract.json", contract)
    return contract


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args(argv)
    report = run(args.output, args.config)
    print(json.dumps({"status": report["status"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
