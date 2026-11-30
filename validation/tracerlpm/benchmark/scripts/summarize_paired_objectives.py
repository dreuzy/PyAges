# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Build an auditable paired relative-L1/relative-L2 benchmark summary."""

from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

import yaml

from pyages import __version__

from .generate_inversion_pilot import expanded_cases
from .run_objective_benchmark import DEFAULT_CONFIGS, _selected_case_ids

PAIR_FIELDS = (
    "observation_sha256",
    "target_sha256",
    "bounds_sha256",
    "initializations_sha256",
)
TIE_ABSOLUTE_TOLERANCE = 1e-12
TIE_RELATIVE_TOLERANCE = 1e-9


def _now() -> str:
    return datetime.now().astimezone().isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _case_index(config_paths: tuple[Path, ...]) -> dict[str, dict]:
    cases: dict[str, dict] = {}
    for config_path in config_paths:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        for case in expanded_cases(config):
            case_id = str(case["case_id"])
            if case_id in cases:
                raise ValueError(
                    f"Identifiant dupliqué entre configurations: {case_id}"
                )
            cases[case_id] = case
    return cases


def _load_result(
    root: Path, case_id: str, branch: str
) -> tuple[dict | None, dict | None]:
    path = root / case_id / "pyages-result.json"
    if not path.is_file():
        return None, {
            "case_id": case_id,
            "branch": branch,
            "kind": "missing",
            "path": str(path),
        }
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, json.JSONDecodeError) as exc:
        return None, {
            "case_id": case_id,
            "branch": branch,
            "kind": "invalid_json",
            "path": str(path),
            "reason": f"{type(exc).__name__}: {exc}",
        }


def _near_boundary(value: float, bounds: Iterable[float]) -> bool:
    lower, upper = (float(item) for item in bounds)
    tolerance = max(1e-8, (upper - lower) * 1e-5)
    return value <= lower + tolerance or value >= upper - tolerance


def _secondary(case: dict, result: dict) -> tuple[str, float, float, list[float]]:
    if case["model"] == "EPM":
        name, parameter, offset = "r", "eta", 1.0
    else:
        name, parameter, offset = "DP", "DP", 0.0
    truth = float(case["true_parameters"][parameter]) - offset
    estimate = float(result["estimated_parameters"][parameter]) - offset
    bounds = [float(value) - offset for value in case["bounds"][parameter]]
    return name, truth, estimate, bounds


def _relative_error(absolute_error: float, truth: float) -> float:
    if truth == 0.0:
        raise ValueError("Une erreur relative de paramètre exige une vérité non nulle")
    return absolute_error / abs(truth)


def _branch_fields(prefix: str, result: dict, case: dict) -> dict[str, Any]:
    _, _, secondary, secondary_bounds = _secondary(case, result)
    tau = float(result["estimated_tau"])
    best_index = int(result["best_attempt_index"])
    attempts = result["attempts"]
    best_start = attempts[best_index]["initial_parameters"]
    metrics = result["metrics"]
    return {
        f"{prefix}_objective": result["objective_name"],
        f"{prefix}_objective_value": float(result["objective_value"]),
        f"{prefix}_optimizer": result["optimizer"],
        f"{prefix}_estimated_tau": tau,
        f"{prefix}_estimated_secondary": secondary,
        f"{prefix}_metric_relative_l1": float(metrics["relative_l1"]),
        f"{prefix}_metric_relative_l2": float(metrics["relative_l2_squared"]),
        f"{prefix}_metric_uncertainty_l2": float(metrics["chi_square"]),
        f"{prefix}_success": bool(result["optimizer_success"]),
        f"{prefix}_message": str(result["optimizer_message"]),
        f"{prefix}_status": int(result["optimizer_status"]),
        f"{prefix}_iterations": int(result["iterations"]),
        f"{prefix}_evaluations": int(result["evaluations"]),
        f"{prefix}_runtime_seconds": float(result["runtime_seconds"]),
        f"{prefix}_boundary_hit": _near_boundary(tau, case["bounds"]["tau"])
        or _near_boundary(secondary, secondary_bounds),
        f"{prefix}_start_count": int(result["attempt_count"]),
        f"{prefix}_best_start_index": best_index,
        f"{prefix}_best_start_json": json.dumps(best_start, sort_keys=True),
    }


def _compatibility_issues(case_id: str, l1: dict, l2: dict) -> list[dict]:
    issues = []
    for branch, result, expected_objective in (
        ("relative_l1", l1, "relative_l1"),
        ("relative_l2", l2, "relative_l2"),
    ):
        if result.get("case_id") != case_id:
            issues.append(
                {
                    "case_id": case_id,
                    "branch": branch,
                    "kind": "case_id_mismatch",
                    "actual": result.get("case_id"),
                }
            )
        if result.get("objective_name") != expected_objective:
            issues.append(
                {
                    "case_id": case_id,
                    "branch": branch,
                    "kind": "objective_mismatch",
                    "actual": result.get("objective_name"),
                    "expected": expected_objective,
                }
            )
        if result.get("provenance", {}).get("pyages_version") != __version__:
            issues.append(
                {
                    "case_id": case_id,
                    "branch": branch,
                    "kind": "version_mismatch",
                    "actual": result.get("provenance", {}).get("pyages_version"),
                    "expected": __version__,
                }
            )
    for field in PAIR_FIELDS:
        actual_l1 = l1.get("provenance", {}).get(field)
        actual_l2 = l2.get("provenance", {}).get(field)
        if actual_l1 != actual_l2:
            issues.append(
                {
                    "case_id": case_id,
                    "kind": "pair_provenance_mismatch",
                    "field": field,
                    "relative_l1": actual_l1,
                    "relative_l2": actual_l2,
                }
            )
    return issues


def paired_row(case: dict, l1: dict, l2: dict) -> dict[str, Any]:
    """Return one complete paired row after independent compatibility checks."""
    case_id = str(case["case_id"])
    issues = _compatibility_issues(case_id, l1, l2)
    if issues:
        raise ValueError(json.dumps(issues, sort_keys=True))
    secondary_name, true_secondary, l1_secondary, _ = _secondary(case, l1)
    _, _, l2_secondary, _ = _secondary(case, l2)
    true_tau = float(case["true_parameters"]["tau"])
    l1_tau_error = abs(float(l1["estimated_tau"]) - true_tau)
    l2_tau_error = abs(float(l2["estimated_tau"]) - true_tau)
    l1_secondary_error = abs(l1_secondary - true_secondary)
    l2_secondary_error = abs(l2_secondary - true_secondary)
    provenance = l1["provenance"]
    row = {
        "case_id": case_id,
        "model": case["model"],
        "true_tau": true_tau,
        "secondary_name": secondary_name,
        "true_secondary": true_secondary,
        "noise_relative_sd": float(case["noise"]["relative_standard_deviation"]),
        "seed": int(case["noise"]["seed"]),
        **{field: provenance[field] for field in PAIR_FIELDS},
        "l1_tau_absolute_error": l1_tau_error,
        "l1_tau_relative_error": _relative_error(l1_tau_error, true_tau),
        "l2_tau_absolute_error": l2_tau_error,
        "l2_tau_relative_error": _relative_error(l2_tau_error, true_tau),
        "l1_secondary_absolute_error": l1_secondary_error,
        "l1_secondary_relative_error": _relative_error(
            l1_secondary_error, true_secondary
        ),
        "l2_secondary_absolute_error": l2_secondary_error,
        "l2_secondary_relative_error": _relative_error(
            l2_secondary_error, true_secondary
        ),
        **_branch_fields("l1", l1, case),
        **_branch_fields("l2", l2, case),
    }
    return row


def _winner(left: float, right: float) -> str:
    tolerance = max(
        TIE_ABSOLUTE_TOLERANCE,
        TIE_RELATIVE_TOLERANCE * max(abs(left), abs(right)),
    )
    if abs(left - right) <= tolerance:
        return "tie"
    return "relative_l1" if left < right else "relative_l2"


def _numeric_summary(values: list[float]) -> dict[str, float]:
    return {
        "mean": statistics.fmean(values),
        "median": statistics.median(values),
        "minimum": min(values),
        "maximum": max(values),
    }


def _group_summary(rows: list[dict]) -> dict[str, Any]:
    wins_tau = {name: 0 for name in ("relative_l1", "relative_l2", "tie")}
    wins_secondary = dict(wins_tau)
    for row in rows:
        wins_tau[
            _winner(row["l1_tau_absolute_error"], row["l2_tau_absolute_error"])
        ] += 1
        wins_secondary[
            _winner(
                row["l1_secondary_absolute_error"],
                row["l2_secondary_absolute_error"],
            )
        ] += 1
    return {
        "case_count": len(rows),
        "success": {
            "relative_l1": sum(bool(row["l1_success"]) for row in rows),
            "relative_l2": sum(bool(row["l2_success"]) for row in rows),
        },
        "boundary_hits": {
            "relative_l1": sum(bool(row["l1_boundary_hit"]) for row in rows),
            "relative_l2": sum(bool(row["l2_boundary_hit"]) for row in rows),
        },
        "wins_tau_absolute_error": wins_tau,
        "wins_secondary_absolute_error": wins_secondary,
        "tau_absolute_error": {
            branch: _numeric_summary(
                [float(row[f"{prefix}_tau_absolute_error"]) for row in rows]
            )
            for branch, prefix in (("relative_l1", "l1"), ("relative_l2", "l2"))
        },
        "secondary_absolute_error": {
            branch: _numeric_summary(
                [float(row[f"{prefix}_secondary_absolute_error"]) for row in rows]
            )
            for branch, prefix in (("relative_l1", "l1"), ("relative_l2", "l2"))
        },
        "evaluations": {
            branch: _numeric_summary(
                [float(row[f"{prefix}_evaluations"]) for row in rows]
            )
            for branch, prefix in (("relative_l1", "l1"), ("relative_l2", "l2"))
        },
        "runtime_seconds": {
            branch: _numeric_summary(
                [float(row[f"{prefix}_runtime_seconds"]) for row in rows]
            )
            for branch, prefix in (("relative_l1", "l1"), ("relative_l2", "l2"))
        },
    }


def summarize_rows(rows: list[dict], issues: list[dict]) -> dict[str, Any]:
    """Calculate deterministic paired and stratified statistics."""
    summary: dict[str, Any] = {
        "schema_version": 1,
        "pair_count": len(rows),
        "issue_count": len(issues),
        "tie_rule": {
            "absolute_tolerance": TIE_ABSOLUTE_TOLERANCE,
            "relative_tolerance": TIE_RELATIVE_TOLERANCE,
        },
        "overall": _group_summary(rows) if rows else None,
        "strata": {},
    }
    definitions = {
        "model": lambda row: str(row["model"]),
        "true_tau": lambda row: format(float(row["true_tau"]), ".12g"),
        "true_secondary": lambda row: (
            f"{row['secondary_name']}={format(float(row['true_secondary']), '.12g')}"
        ),
        "noise_relative_sd": lambda row: format(
            float(row["noise_relative_sd"]), ".12g"
        ),
        "boundary_category": lambda row: (
            "either_boundary"
            if row["l1_boundary_hit"] or row["l2_boundary_hit"]
            else "neither_boundary"
        ),
    }
    for name, key_function in definitions.items():
        grouped: dict[str, list[dict]] = {}
        for row in rows:
            grouped.setdefault(key_function(row), []).append(row)
        summary["strata"][name] = {
            key: _group_summary(selected) for key, selected in sorted(grouped.items())
        }
    return summary


def _markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# Paired relative-L1 / relative-L2 summary",
        "",
        f"- Valid pairs: {summary['pair_count']}",
        f"- Missing, invalid, or incompatible results: {summary['issue_count']}",
        (
            "- Tie rule: absolute difference <= "
            f"{TIE_ABSOLUTE_TOLERANCE:g} or relative difference <= "
            f"{TIE_RELATIVE_TOLERANCE:g}."
        ),
        "",
    ]
    if summary["overall"] is None:
        lines.append("No valid pair is available.")
        return "\n".join(lines) + "\n"
    overall = summary["overall"]
    lines.extend(
        [
            "| Measure | relative_l1 | relative_l2 |",
            "|---|---:|---:|",
            (
                f"| Numerical successes | {overall['success']['relative_l1']} | "
                f"{overall['success']['relative_l2']} |"
            ),
            (
                f"| Boundary hits | {overall['boundary_hits']['relative_l1']} | "
                f"{overall['boundary_hits']['relative_l2']} |"
            ),
            (
                "| Median absolute tau error | "
                f"{overall['tau_absolute_error']['relative_l1']['median']:.6g} | "
                f"{overall['tau_absolute_error']['relative_l2']['median']:.6g} |"
            ),
            (
                "| Median absolute secondary error | "
                f"{overall['secondary_absolute_error']['relative_l1']['median']:.6g} | "
                f"{overall['secondary_absolute_error']['relative_l2']['median']:.6g} |"
            ),
            (
                "| Median evaluations | "
                f"{overall['evaluations']['relative_l1']['median']:.6g} | "
                f"{overall['evaluations']['relative_l2']['median']:.6g} |"
            ),
            (
                "| Median runtime (s) | "
                f"{overall['runtime_seconds']['relative_l1']['median']:.6g} | "
                f"{overall['runtime_seconds']['relative_l2']['median']:.6g} |"
            ),
            "",
            "The JSON output contains the complete model, age, width, noise, and "
            "boundary stratifications. Numerical minimization, fit metrics, and "
            "parameter recovery remain separate quantities.",
        ]
    )
    return "\n".join(lines) + "\n"


def summarize(
    *,
    relative_l1_dir: Path,
    relative_l2_dir: Path,
    output_dir: Path,
    config_paths: tuple[Path, ...] = DEFAULT_CONFIGS,
    case_file: Path | None = None,
    command: list[str] | None = None,
) -> dict[str, Any]:
    """Write paired rows, summaries, provenance, checksums, and issue inventory."""
    relative_l1_dir = relative_l1_dir.resolve()
    relative_l2_dir = relative_l2_dir.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    cases = _case_index(tuple(path.resolve() for path in config_paths))
    selected = _selected_case_ids(case_file)
    case_ids = sorted(cases if selected is None else selected)
    unknown = sorted(set(case_ids) - set(cases))
    if unknown:
        raise ValueError(f"Cas sélectionnés absents des configurations: {unknown}")
    rows = []
    issues = []
    for case_id in case_ids:
        l1, issue_l1 = _load_result(relative_l1_dir, case_id, "relative_l1")
        l2, issue_l2 = _load_result(relative_l2_dir, case_id, "relative_l2")
        issues.extend(issue for issue in (issue_l1, issue_l2) if issue is not None)
        if l1 is None or l2 is None:
            continue
        compatibility = _compatibility_issues(case_id, l1, l2)
        if compatibility:
            issues.extend(compatibility)
            continue
        rows.append(paired_row(cases[case_id], l1, l2))

    results_path = output_dir / "results-paired.csv"
    if rows:
        with results_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(
                stream, fieldnames=list(rows[0]), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(rows)
    else:
        results_path.write_text("case_id\n", encoding="utf-8", newline="\n")
    issues_path = output_dir / "failures-incompatible.json"
    _write_json(
        issues_path,
        {"schema_version": 1, "issue_count": len(issues), "issues": issues},
    )
    summary = summarize_rows(rows, issues)
    summary["generated_at"] = _now()
    summary_path = output_dir / "summary.json"
    _write_json(summary_path, summary)
    markdown_path = output_dir / "summary.md"
    markdown_path.write_text(_markdown(summary), encoding="utf-8", newline="\n")
    manifest = {
        "schema_version": 1,
        "created_at": _now(),
        "command": command or [],
        "pyages_version": __version__,
        "relative_l1_results": str(relative_l1_dir),
        "relative_l2_results": str(relative_l2_dir),
        "input_manifests": [
            {
                "path": str(path),
                "sha256": _sha256(path),
            }
            for path in (
                relative_l1_dir / "campaign-manifest.json",
                relative_l2_dir / "campaign-manifest.json",
            )
            if path.is_file()
        ],
        "configs": [
            {"path": str(path.resolve()), "sha256": _sha256(path.resolve())}
            for path in config_paths
        ],
        "case_file": None if case_file is None else str(case_file.resolve()),
        "expected_case_count": len(case_ids),
        "paired_case_count": len(rows),
        "issue_count": len(issues),
        "outputs": [
            results_path.name,
            summary_path.name,
            markdown_path.name,
            issues_path.name,
            "checksums.sha256",
        ],
    }
    manifest_path = output_dir / "campaign-manifest.json"
    _write_json(manifest_path, manifest)
    checksum_paths = [
        results_path,
        summary_path,
        markdown_path,
        manifest_path,
        issues_path,
    ]
    (output_dir / "checksums.sha256").write_text(
        "".join(f"{_sha256(path)}  {path.name}\n" for path in checksum_paths),
        encoding="utf-8",
        newline="\n",
    )
    return summary


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relative-l1", type=Path, required=True)
    parser.add_argument("--relative-l2", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", action="append", type=Path, dest="configs")
    parser.add_argument("--case-file", type=Path)
    args = parser.parse_args()
    summary = summarize(
        relative_l1_dir=args.relative_l1,
        relative_l2_dir=args.relative_l2,
        output_dir=args.output,
        config_paths=tuple(args.configs or DEFAULT_CONFIGS),
        case_file=args.case_file,
        command=[sys.executable, "-m", __spec__.name, *sys.argv[1:]],
    )
    print(json.dumps(summary, indent=2))
    if summary["issue_count"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
