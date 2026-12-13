# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validate the portable USGS campaign contract without recomputing MCMC."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

import pandas as pd

from .common import execution_metadata, semantic_tree_manifest, write_json
from .sources import TRACERLPM_WORKBOOK_SHA256, USGS_ARCHIVE_SHA256

EXPECTED_COUNTS = {
    "source_rows": 1282,
    "distinct_cases_after_multi_date_grouping": 1279,
    "included_cases": 1138,
    "blocked_cases": 141,
    "unique_histories": 164,
}
EXPECTED_BLOCKERS = {"published_bmm_4he_output_semantics_unresolved": 141}
EXPECTED_BASE_INPUTS_BY_OS = {
    "nt": {
        "semantic_sha256": "9E4C82D194DC9A6F4267B603955CE2C4504A5570BDEC09BB904D6920EB98CAF1",
        "file_count": 3906,
        "size_bytes": 87052041,
    },
    "posix": {
        "semantic_sha256": "11C0C0148769286CF03D55B058D847A13D96D7B506EB53763C29F72DDC270557",
        "file_count": 3906,
        "size_bytes": 86980683,
    },
}
# pandas-generated CSV inputs retain the host line-ending convention. Both
# manifests are exact goldens for the same semantic inputs on supported hosts.
EXPECTED_BASE_INPUTS = EXPECTED_BASE_INPUTS_BY_OS[os.name]
KNOWN_HISTORICAL_FAILURE = "CVALPAS1-05__L1085"
ABSOLUTE_WINDOWS_PATH = re.compile(r"(?i)(?:^|[\"'\s,:])(?:[a-z]:[\\/]|\\\\)")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _check(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def _path_leaks(campaign: Path) -> list[str]:
    candidates = [
        campaign / "campaign_plan.json",
        campaign / "case_registry.csv",
        campaign / "history_manifest.csv",
    ]
    candidates.extend((campaign / "inputs").rglob("*.json"))
    candidates.extend((campaign / "inputs").rglob("*.yaml"))
    leaks = []
    for path in candidates:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if ABSOLUTE_WINDOWS_PATH.search(text) or "pyages-runs" in text.lower():
            leaks.append(path.relative_to(campaign).as_posix())
    return sorted(set(leaks))


def _result_counts(campaign: Path, keys: list[str]) -> tuple[dict[str, int], list[str]]:
    counts = {
        "direct_successes": 0,
        "direct_failures": 0,
        "mcmc_successes": 0,
        "mcmc_failures": 0,
        "pilot_chains": 0,
        "production_chains": 0,
    }
    integrity_issues: list[str] = []
    for key in keys:
        root = campaign / "results" / key
        direct = (root / "direct" / "result.json").is_file()
        analysis = (root / "analysis" / "result.json").is_file()
        direct_failure = (campaign / "failures" / f"{key}__direct.json").is_file()
        mcmc_failure = (campaign / "failures" / f"{key}__mcmc.json").is_file()
        chain_counts = {}
        for stage in ("pilot", "production"):
            chain_root = root / stage / "chains"
            json_chains = {path.stem for path in chain_root.glob("chain_*.json")}
            csv_chains = {
                path.name.removesuffix(".csv.gz")
                for path in chain_root.glob("chain_*.csv.gz")
            }
            chain_counts[stage] = len(json_chains & csv_chains)
            if json_chains != csv_chains:
                integrity_issues.append(f"{key}:{stage}:unpaired_chain_files")
        pilot = chain_counts["pilot"]
        production = chain_counts["production"]
        counts["direct_successes"] += int(direct)
        counts["direct_failures"] += int(direct_failure)
        counts["mcmc_successes"] += int(analysis)
        counts["mcmc_failures"] += int(mcmc_failure)
        counts["pilot_chains"] += pilot
        counts["production_chains"] += production
        if analysis and (pilot != 6 or production != 6):
            integrity_issues.append(f"{key}:successful_analysis_incomplete_chains")
        if analysis == mcmc_failure:
            integrity_issues.append(f"{key}:mcmc_terminal_state_not_exclusive")
        if direct and direct_failure:
            integrity_issues.append(f"{key}:direct_success_and_failure")
    return counts, integrity_issues


def validate_campaign(
    campaign: Path,
    *,
    level: str = "prepared",
    write_report: bool = True,
) -> dict[str, Any]:
    """Validate prepared, completed, or publication-level campaign evidence."""
    campaign = campaign.resolve()
    if level not in {"prepared", "completed", "publication"}:
        raise ValueError(f"unknown validation level {level!r}")
    errors: list[str] = []
    warnings: list[str] = []

    required = [
        "campaign_plan.json",
        "case_registry.csv",
        "history_manifest.csv",
        "prepared_inputs_manifest.json",
        "sources/source_audit.json",
        "inputs/uz_overlay/policy.json",
        "inputs/uz_overlay/overlay_manifest.csv",
    ]
    for relative in required:
        _check(
            (campaign / relative).is_file(),
            f"missing required file: {relative}",
            errors,
        )
    if errors:
        report = {
            "schema_version": 1,
            "level": level,
            "status": "failed",
            "errors": errors,
            "warnings": warnings,
        }
        if write_report:
            write_json(
                campaign / "validation" / "validation_contract.json",
                report,
                canonical=True,
            )
            write_json(
                campaign / "validation" / "validation_execution.json",
                execution_metadata(),
            )
        return report

    plan = _read_json(campaign / "campaign_plan.json")
    _check(
        plan.get("counts") == EXPECTED_COUNTS,
        "campaign counts differ from the 1282/1279/1138/141/164 contract",
        errors,
    )
    _check(
        plan.get("blocked_reason_counts") == EXPECTED_BLOCKERS,
        "blocked reason population differs from the 141-case contract",
        errors,
    )

    registry = pd.read_csv(campaign / "case_registry.csv", dtype=str).fillna("")
    included = registry[registry["campaign_status"].eq("included_full_campaign")]
    blocked = registry[registry["campaign_status"].eq("blocked")]
    keys = included["candidate_key"].astype(str).tolist()
    _check(
        len(registry) == 1279,
        f"registry has {len(registry)} rows, expected 1279",
        errors,
    )
    _check(
        len(keys) == len(set(keys)) == 1138,
        "included registry keys are not 1138 unique cases",
        errors,
    )
    _check(
        len(blocked) == 141,
        f"registry has {len(blocked)} blocked rows, expected 141",
        errors,
    )
    _check(
        set(blocked["blockers"]) == set(EXPECTED_BLOCKERS),
        "blocked rows have unexpected reasons",
        errors,
    )
    histories = pd.read_csv(campaign / "history_manifest.csv", dtype=str).fillna("")
    _check(
        len(histories) == 164,
        f"history manifest has {len(histories)} rows, expected 164",
        errors,
    )
    case_files = list((campaign / "inputs" / "cases").glob("*/case.json"))
    _check(
        len(case_files) == 1138,
        f"base inputs contain {len(case_files)} cases, expected 1138",
        errors,
    )

    source_audit = _read_json(campaign / "sources" / "source_audit.json")
    _check(
        source_audit["source_archive"]["sha256"] == USGS_ARCHIVE_SHA256,
        "USGS archive SHA-256 mismatch",
        errors,
    )
    _check(
        source_audit["tracerlpm_workbook"]["sha256"] == TRACERLPM_WORKBOOK_SHA256,
        "TracerLPM workbook SHA-256 mismatch",
        errors,
    )

    policy = _read_json(campaign / "inputs" / "uz_overlay" / "policy.json")
    overlay = pd.read_csv(campaign / "inputs" / "uz_overlay" / "overlay_manifest.csv")
    _check(
        policy.get("positive_uz_cases") == 116,
        "UZ policy does not contain 116 positive cases",
        errors,
    )
    _check(
        policy.get("modified_observations") == 332 and len(overlay) == 332,
        "UZ overlay does not contain 332 modified observations",
        errors,
    )
    _check(
        float(policy.get("final_offset_years", 0.0)) == 0.25,
        "UZ final offset is not +0.25 year",
        errors,
    )
    _check(
        set(policy.get("active_treatments", [])) == {"-99", "by uz parm"},
        "UZ active-treatment contract differs",
        errors,
    )
    _check(
        set(policy.get("inactive_treatments", [])) == {"0"},
        "UZ inactive-treatment contract differs",
        errors,
    )

    expected_inputs = _read_json(campaign / "prepared_inputs_manifest.json")
    actual_inputs = semantic_tree_manifest(campaign / "inputs")
    _check(
        expected_inputs == actual_inputs,
        "prepared input tree differs from its semantic manifest",
        errors,
    )
    base_inputs = semantic_tree_manifest(
        campaign / "inputs", exclude_prefixes=("uz_overlay",)
    )
    base_summary = {
        "semantic_sha256": base_inputs["semantic_sha256"],
        "file_count": len(base_inputs["files"]),
        "size_bytes": sum(item["size_bytes"] for item in base_inputs["files"]),
    }
    _check(
        base_summary == EXPECTED_BASE_INPUTS,
        f"base input golden differs: {base_summary}",
        errors,
    )
    _check(
        plan.get("base_inputs_manifest") == EXPECTED_BASE_INPUTS,
        "campaign plan does not record the base input golden",
        errors,
    )
    leaks = _path_leaks(campaign)
    _check(
        not leaks,
        f"absolute or external paths found in semantic inputs: {leaks[:10]}",
        errors,
    )

    result_counts: dict[str, int] | None = None
    if level in {"completed", "publication"}:
        result_counts, integrity_issues = _result_counts(campaign, keys)
        _check(
            result_counts["direct_successes"] == 1138,
            "completed campaign must contain 1138 direct successes",
            errors,
        )
        _check(
            result_counts["direct_failures"] == 0,
            "completed campaign contains direct failures",
            errors,
        )
        terminals = result_counts["mcmc_successes"] + result_counts["mcmc_failures"]
        _check(
            terminals == 1138,
            f"MCMC terminal count is {terminals}, expected 1138",
            errors,
        )
        _check(
            result_counts["mcmc_successes"] >= 1137,
            "fewer than the historical 1137 MCMC successes",
            errors,
        )
        _check(
            result_counts["mcmc_failures"] <= 1, "more than one MCMC failure", errors
        )
        _check(
            not integrity_issues,
            f"result integrity issues: {integrity_issues[:10]}",
            errors,
        )
        if result_counts["mcmc_failures"] == 1:
            failed = {
                path.name.removesuffix("__mcmc.json")
                for path in (campaign / "failures").glob("*__mcmc.json")
            }
            _check(
                failed == {KNOWN_HISTORICAL_FAILURE},
                f"unexpected MCMC failure set: {sorted(failed)}",
                errors,
            )
        expected_chains = result_counts["mcmc_successes"] * 6
        _check(
            result_counts["pilot_chains"] >= expected_chains,
            "fewer pilot chains than successful MCMC cases require",
            errors,
        )
        _check(
            result_counts["production_chains"] >= expected_chains,
            "fewer production chains than successful MCMC cases require",
            errors,
        )
        if result_counts["mcmc_successes"] == 1137:
            _check(
                result_counts["pilot_chains"] + result_counts["production_chains"]
                == 13644,
                "historical one-failure campaign must contain 13644 completed chains",
                errors,
            )

    if level == "publication" and not policy.get("forward_validation_performed", False):
        errors.append("publication validation requires UZ forward-variant validation")

    report = {
        "schema_version": 1,
        "level": level,
        "status": "passed" if not errors else "failed",
        "counts": EXPECTED_COUNTS,
        "uz": {
            "positive_cases": int(policy["positive_uz_cases"]),
            "modified_observations": len(overlay),
            "final_offset_years": float(policy["final_offset_years"]),
            "forward_validation_performed": bool(
                policy.get("forward_validation_performed")
            ),
        },
        "result_counts": result_counts,
        "errors": errors,
        "warnings": warnings,
        "prepared_inputs_semantic_sha256": expected_inputs["semantic_sha256"],
    }
    if write_report:
        write_json(
            campaign / "validation" / "validation_contract.json", report, canonical=True
        )
        write_json(
            campaign / "validation" / "validation_execution.json", execution_metadata()
        )
    return report


def main() -> None:
    """Validate a USGS campaign root from command-line options."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument(
        "--level", choices=("prepared", "completed", "publication"), default="prepared"
    )
    arguments = parser.parse_args()
    report = validate_campaign(arguments.campaign, level=arguments.level)
    print(
        json.dumps(
            {"status": report["status"], "errors": report["errors"]}, ensure_ascii=False
        )
    )
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
