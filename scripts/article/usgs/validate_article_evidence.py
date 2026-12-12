# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validate the checked-in 900-case/705-posterior USGS article evidence."""

from __future__ import annotations

import argparse
import csv
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from scripts.common.io import write_json_atomic
from scripts.common.provenance import sha256_file

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CATALOG = ROOT / "docs/studies/usgs-tracerlpm"
EXPECTED_COUNTS = {
    "deterministic_cases": 900,
    "standard_mcmc_cases": 705,
    "qualified": 705,
    "not_qualified": 0,
    "historical_compatibility_without_standard_mcmc": 195,
    "missing_final_chain_sets": 0,
}
REQUIRED_RECOVERY_TOKENS = (
    "recovery_promoted",
    "recovery_hard_remaining",
    "warm_extension",
)
USGS_GATES = {
    "max_rhat": 1.10,
    "min_bulk_ess": 100.0,
    "min_tail_ess": 100.0,
}


def _now() -> str:
    return datetime.now(ZoneInfo("Europe/Paris")).isoformat()


def _mapping(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return payload


def _finite_number(value: object) -> float | None:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def validate(catalog_root: Path) -> dict[str, Any]:  # noqa: C901
    """Return the semantic release contract for the reader-facing evidence."""
    catalog_root = catalog_root.resolve()
    data = catalog_root / "data"
    paths = {
        "metadata": data / "catalog_metadata.json",
        "csv": data / "case_catalog.csv",
        "jsonl": data / "case_catalog.jsonl",
        "posterior_report": catalog_root / "posterior-results.md",
    }
    errors = [
        f"missing article evidence: {path}"
        for path in paths.values()
        if not path.is_file()
    ]
    if errors:
        return {
            "schema_version": 1,
            "validated_at": _now(),
            "status": "invalid",
            "counts": {},
            "files": {},
            "errors": errors,
        }

    metadata = _mapping(paths["metadata"])
    raw_counts = metadata.get("counts")
    counts = dict(raw_counts) if isinstance(raw_counts, dict) else {}
    for name, expected in EXPECTED_COUNTS.items():
        if counts.get(name) != expected:
            errors.append(
                f"catalog count {name!r} must be {expected}, found {counts.get(name)!r}"
            )

    records: list[dict[str, Any]] = []
    with paths["jsonl"].open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            if not isinstance(record, dict):
                errors.append(f"catalog JSONL line {line_number} is not an object")
                continue
            records.append(record)
    keys = [str(record.get("candidate_key", "")) for record in records]
    if len(records) != EXPECTED_COUNTS["deterministic_cases"]:
        errors.append(f"catalog JSONL must contain 900 records, found {len(records)}")
    if len(set(keys)) != len(keys) or any(not key for key in keys):
        errors.append("catalog JSONL case keys are missing or duplicated")

    qualified = 0
    not_qualified = 0
    without_mcmc = 0
    warm_cases: list[str] = []
    missing_chain_cases: list[str] = []
    inconsistent_qualified_cases: list[str] = []
    failed_gate_cases: list[str] = []
    for record in records:
        key = str(record.get("candidate_key"))
        mcmc = record.get("mcmc")
        if not isinstance(mcmc, dict):
            errors.append(f"case {key} has no MCMC object")
            continue
        status = mcmc.get("qualified")
        if status is True:
            qualified += 1
            if mcmc.get("status") != "qualified":
                inconsistent_qualified_cases.append(key)
            if mcmc.get("missing_chains") is not False:
                missing_chain_cases.append(key)
            max_rhat = _finite_number(mcmc.get("max_rhat"))
            min_bulk = _finite_number(mcmc.get("min_bulk_ess"))
            min_tail = _finite_number(mcmc.get("min_tail_ess"))
            if (
                max_rhat is None
                or max_rhat > USGS_GATES["max_rhat"]
                or min_bulk is None
                or min_bulk < USGS_GATES["min_bulk_ess"]
                or min_tail is None
                or min_tail < USGS_GATES["min_tail_ess"]
            ):
                failed_gate_cases.append(key)
        elif status is False:
            not_qualified += 1
        else:
            without_mcmc += 1
        if mcmc.get("stage") == "warm-restart tempered extension":
            warm_cases.append(str(record.get("candidate_key")))
    if (qualified, not_qualified, without_mcmc) != (705, 0, 195):
        errors.append(
            "catalog JSONL posterior partition must be 705 qualified, 0 "
            f"non-qualified and 195 without standard MCMC; found "
            f"{qualified}, {not_qualified}, {without_mcmc}"
        )
    if inconsistent_qualified_cases:
        errors.append(
            "qualified flags disagree with the terminal MCMC status for: "
            + ", ".join(inconsistent_qualified_cases)
        )
    if missing_chain_cases:
        errors.append(
            "qualified cases lack a complete final chain set: "
            + ", ".join(missing_chain_cases)
        )
    if failed_gate_cases:
        errors.append(
            "qualified cases violate the registered 1.10/100/100 gates: "
            + ", ".join(failed_gate_cases)
        )
    if warm_cases != ["HPAQPAS1-71__L1163"]:
        errors.append(
            "the final warm-restart evidence must select only "
            f"HPAQPAS1-71__L1163; found {warm_cases}"
        )

    with paths["csv"].open(encoding="utf-8-sig", newline="") as stream:
        csv_keys = [str(row.get("candidate_key", "")) for row in csv.DictReader(stream)]
    if csv_keys != keys:
        errors.append("CSV and JSONL case ordering or identities differ")

    sources = metadata.get("sources")
    recoveries = (
        sources.get("recovery_protocols") if isinstance(sources, dict) else None
    )
    recovery_names = [
        str(entry.get("root", ""))
        for entry in recoveries or []
        if isinstance(entry, dict)
    ]
    for token in REQUIRED_RECOVERY_TOKENS:
        if not any(token in name for name in recovery_names):
            errors.append(f"catalog provenance omits the {token!r} recovery campaign")

    report_text = paths["posterior_report"].read_text(encoding="utf-8")
    if "705 met the registered numerical gates" not in report_text or (
        "0 did not meet every gate" not in report_text
    ):
        errors.append("posterior report does not state the final 705/705 result")

    files = {
        name: {
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for name, path in paths.items()
    }
    return {
        "schema_version": 1,
        "validated_at": _now(),
        "status": "valid" if not errors else "invalid",
        "counts": {
            "deterministic_cases": len(records),
            "standard_mcmc_cases": qualified + not_qualified,
            "qualified": qualified,
            "not_qualified": not_qualified,
            "historical_compatibility_without_standard_mcmc": without_mcmc,
            "missing_final_chain_sets": len(missing_chain_cases),
            "warm_restart_cases": warm_cases,
        },
        "recovery_roots": recovery_names,
        "files": files,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    """Validate the checked-in USGS article evidence from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-root", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    report = validate(args.catalog_root)
    write_json_atomic(args.output, report)
    print(json.dumps(report["counts"], ensure_ascii=False, sort_keys=True))
    return 0 if report["status"] == "valid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
