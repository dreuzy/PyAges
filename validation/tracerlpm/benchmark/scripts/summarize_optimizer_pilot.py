# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Compare Powell and L-BFGS-B numerically on the objective-study pilot."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any

OBJECTIVES = ("relative_l1", "relative_l2")
OPTIMIZERS = ("powell", "l-bfgs-b")
OBJECTIVE_TIE_ABSOLUTE = 1e-10
OBJECTIVE_TIE_RELATIVE = 1e-4
ATTEMPT_SUCCESS_RATE_PRIORITY_GAP = 0.05


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _finite_attempt_values(result: dict) -> list[float]:
    return [
        float(attempt["objective"])
        for attempt in result["attempts"]
        if attempt.get("objective") is not None
        and math.isfinite(float(attempt["objective"]))
    ]


def _attempt_metrics(result: dict) -> dict[str, float | int]:
    attempts = result["attempts"]
    values = _finite_attempt_values(result)
    best = min(values)
    near_tolerance = max(OBJECTIVE_TIE_ABSOLUTE, OBJECTIVE_TIE_RELATIVE * abs(best))
    return {
        "attempt_count": len(attempts),
        "successful_attempt_count": sum(bool(item["success"]) for item in attempts),
        "finite_attempt_count": len(values),
        "near_best_attempt_count": sum(
            abs(value - best) <= near_tolerance for value in values
        ),
        "relative_attempt_objective_spread": (max(values) - best)
        / max(abs(best), OBJECTIVE_TIE_ABSOLUTE),
    }


def _objective_winner(powell: float, lbfgsb: float) -> str:
    tolerance = max(
        OBJECTIVE_TIE_ABSOLUTE,
        OBJECTIVE_TIE_RELATIVE * max(abs(powell), abs(lbfgsb)),
    )
    if abs(powell - lbfgsb) <= tolerance:
        return "tie"
    return "powell" if powell < lbfgsb else "l-bfgs-b"


def _boundary_hit(result: dict) -> bool:
    for name, bounds in result["parameter_bounds"].items():
        lower, upper = (float(value) for value in bounds)
        tolerance = max(1e-8, (upper - lower) * 1e-5)
        estimate = float(result["estimated_parameters"][name])
        if estimate <= lower + tolerance or estimate >= upper - tolerance:
            return True
    return False


def _read_cases(case_file: Path) -> list[str]:
    payload = _load(case_file)
    return [str(case_id) for case_id in payload["case_ids"]]


def _result_path(pilot_dir: Path, objective: str, optimizer: str, case_id: str) -> Path:
    return pilot_dir / objective / optimizer / case_id / "pyages-result.json"


def _row(
    pilot_dir: Path,
    objective: str,
    case_id: str,
) -> tuple[dict[str, Any], dict[str, dict]]:
    results = {
        optimizer: _load(_result_path(pilot_dir, objective, optimizer, case_id))
        for optimizer in OPTIMIZERS
    }
    reference = results["powell"]
    for optimizer, result in results.items():
        if result["case_id"] != case_id:
            raise ValueError(f"case_id incompatible pour {optimizer}: {case_id}")
        if result["objective_name"] != objective:
            raise ValueError(f"objectif incompatible pour {optimizer}: {case_id}")
        if result["optimizer"] != optimizer:
            raise ValueError(f"optimiseur incompatible pour {optimizer}: {case_id}")
        if result["provenance"] != reference["provenance"]:
            raise ValueError(f"provenance non appariée pour {optimizer}: {case_id}")
        if result["initial_values"] != reference["initial_values"]:
            raise ValueError(f"départs non appariés pour {optimizer}: {case_id}")
        if result["parameter_bounds"] != reference["parameter_bounds"]:
            raise ValueError(f"bornes non appariées pour {optimizer}: {case_id}")
    row: dict[str, Any] = {
        "case_id": case_id,
        "model": reference["model"],
        "objective": objective,
        "start_count": reference["attempt_count"],
        "objective_winner": _objective_winner(
            float(results["powell"]["objective_value"]),
            float(results["l-bfgs-b"]["objective_value"]),
        ),
    }
    for optimizer, result in results.items():
        prefix = "powell" if optimizer == "powell" else "lbfgsb"
        row.update(
            {
                f"{prefix}_success": bool(result["optimizer_success"]),
                f"{prefix}_objective_value": float(result["objective_value"]),
                f"{prefix}_evaluations": int(result["evaluations"]),
                f"{prefix}_runtime_seconds": float(result["runtime_seconds"]),
                f"{prefix}_boundary_hit": _boundary_hit(result),
                f"{prefix}_best_start_index": int(result["best_attempt_index"]),
                **{
                    f"{prefix}_{name}": value
                    for name, value in _attempt_metrics(result).items()
                },
            }
        )
    return row, results


def _summary(rows: list[dict]) -> dict[str, Any]:
    by_optimizer = {}
    for optimizer, prefix in (("powell", "powell"), ("l-bfgs-b", "lbfgsb")):
        attempts = sum(int(row[f"{prefix}_attempt_count"]) for row in rows)
        successful_attempts = sum(
            int(row[f"{prefix}_successful_attempt_count"]) for row in rows
        )
        finite_attempts = sum(
            int(row[f"{prefix}_finite_attempt_count"]) for row in rows
        )
        by_optimizer[optimizer] = {
            "selected_solution_successes": sum(
                bool(row[f"{prefix}_success"]) for row in rows
            ),
            "finite_selected_objectives": sum(
                math.isfinite(float(row[f"{prefix}_objective_value"])) for row in rows
            ),
            "attempts": attempts,
            "successful_attempts": successful_attempts,
            "attempt_success_rate": successful_attempts / attempts,
            "finite_attempts": finite_attempts,
            "near_best_attempts": sum(
                int(row[f"{prefix}_near_best_attempt_count"]) for row in rows
            ),
            "boundary_hits": sum(
                bool(row[f"{prefix}_boundary_hit"]) for row in rows
            ),
            "median_relative_attempt_objective_spread": statistics.median(
                float(row[f"{prefix}_relative_attempt_objective_spread"])
                for row in rows
            ),
            "total_evaluations": sum(int(row[f"{prefix}_evaluations"]) for row in rows),
            "median_evaluations": statistics.median(
                int(row[f"{prefix}_evaluations"]) for row in rows
            ),
            "total_runtime_seconds": sum(
                float(row[f"{prefix}_runtime_seconds"]) for row in rows
            ),
            "median_runtime_seconds": statistics.median(
                float(row[f"{prefix}_runtime_seconds"]) for row in rows
            ),
        }
    wins = {
        objective: {
            winner: sum(
                row["objective"] == objective and row["objective_winner"] == winner
                for row in rows
            )
            for winner in (*OPTIMIZERS, "tie")
        }
        for objective in OBJECTIVES
    }
    return {"optimizers": by_optimizer, "objective_minimization": wins}


def _recommend(summary: dict[str, Any], result_count: int) -> tuple[str, list[str]]:
    stats = summary["optimizers"]
    eligible = [
        optimizer
        for optimizer in OPTIMIZERS
        if stats[optimizer]["selected_solution_successes"] == result_count
        and stats[optimizer]["finite_selected_objectives"] == result_count
        and stats[optimizer]["finite_attempts"] == stats[optimizer]["attempts"]
    ]
    if len(eligible) == 1:
        return eligible[0], ["only optimizer with complete finite selected solutions"]
    if not eligible:
        return "none", ["no optimizer met the numerical eligibility gate"]
    rate_gap = stats["powell"]["attempt_success_rate"] - stats["l-bfgs-b"][
        "attempt_success_rate"
    ]
    if abs(rate_gap) >= ATTEMPT_SUCCESS_RATE_PRIORITY_GAP:
        selected = "powell" if rate_gap > 0.0 else "l-bfgs-b"
        return selected, [
            "both selected solutions passed, but the multi-start success-rate gap "
            f"({abs(rate_gap):.3f}) exceeded the predeclared 0.05 priority threshold"
        ]
    wins = summary["objective_minimization"]
    totals = {
        optimizer: sum(wins[objective][optimizer] for objective in OBJECTIVES)
        for optimizer in OPTIMIZERS
    }
    if abs(totals["powell"] - totals["l-bfgs-b"]) >= 2:
        selected = max(totals, key=totals.get)
        return selected, ["substantively minimized the selected objectives more often"]
    selected = min(
        eligible,
        key=lambda optimizer: stats[optimizer]["total_evaluations"],
    )
    return selected, ["numerical gates tied; selected by total evaluation cost"]


def _markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Objective × optimizer pilot report",
        "",
        f"Recommendation for the common optimizer: **{report['recommendation']}**.",
        "",
        "The recommendation uses numerical behavior only; parameter-recovery "
        "errors are deliberately excluded from optimizer selection.",
        "",
        "| Optimizer | selected successes | successful starts | finite starts | boundaries | evaluations | runtime (s) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for optimizer in OPTIMIZERS:
        stats = summary["optimizers"][optimizer]
        lines.append(
            f"| {optimizer} | {stats['selected_solution_successes']}/{report['result_count']} "
            f"| {stats['successful_attempts']}/{stats['attempts']} "
            f"| {stats['finite_attempts']}/{stats['attempts']} "
            f"| {stats['boundary_hits']} "
            f"| {stats['total_evaluations']} "
            f"| {stats['total_runtime_seconds']:.3f} |"
        )
    lines.extend(["", "Selected-objective comparisons (substantive tie tolerance 1e-4):", ""])
    for objective in OBJECTIVES:
        wins = summary["objective_minimization"][objective]
        lines.append(
            f"- {objective}: Powell {wins['powell']}, L-BFGS-B "
            f"{wins['l-bfgs-b']}, ties {wins['tie']}."
        )
    lines.extend(["", "Decision rationale:", ""])
    lines.extend(f"- {reason}" for reason in report["recommendation_reasons"])
    lines.extend(
        [
            "",
            "The complete paired L1/L2 summaries are stored separately for each "
            "optimizer. Boundary solutions and failed starts remain in the evidence.",
        ]
    )
    return "\n".join(lines) + "\n"


def summarize(*, pilot_dir: Path, case_file: Path, output_dir: Path) -> dict[str, Any]:
    """Write the optimizer-comparison rows and recommendation report."""
    pilot_dir = pilot_dir.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    case_ids = _read_cases(case_file)
    rows = []
    for objective in OBJECTIVES:
        for case_id in case_ids:
            row, _ = _row(pilot_dir, objective, case_id)
            rows.append(row)
    summary = _summary(rows)
    recommendation, reasons = _recommend(summary, len(rows))
    report = {
        "schema_version": 1,
        "created_at": datetime.now().astimezone().isoformat(),
        "selection_contract": {
            "eligibility": (
                "all selected solutions successful and finite; all start objectives finite"
            ),
            "priority_1": (
                "attempt success-rate difference of at least 0.05"
            ),
            "priority_2": (
                "at least two more substantive selected-objective wins"
            ),
            "priority_3": "lower total evaluation count",
            "objective_tie_absolute": OBJECTIVE_TIE_ABSOLUTE,
            "objective_tie_relative": OBJECTIVE_TIE_RELATIVE,
            "uses_parameter_truth": False,
        },
        "pilot_dir": str(pilot_dir),
        "case_file": str(case_file.resolve()),
        "case_count": len(case_ids),
        "result_count": len(rows),
        "summary": summary,
        "recommendation": recommendation,
        "recommendation_reasons": reasons,
    }
    csv_path = output_dir / "optimizer-comparison.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report_path = output_dir / "pilot-report.json"
    report_path.write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    markdown_path = output_dir / "pilot-report.md"
    markdown_path.write_text(_markdown(report), encoding="utf-8", newline="\n")
    checksums = output_dir / "pilot-checksums.sha256"
    checksums.write_text(
        "".join(
            f"{_sha256(path)}  {path.name}\n"
            for path in (csv_path, report_path, markdown_path)
        ),
        encoding="utf-8",
        newline="\n",
    )
    return report


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path, required=True)
    parser.add_argument("--case-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = summarize(
        pilot_dir=args.pilot,
        case_file=args.case_file,
        output_dir=args.output,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
