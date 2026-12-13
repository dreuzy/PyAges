# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validate a separately stored evidence archive without executing its code."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

from scripts.common.provenance import sha256_file

IDENTITIES = ("pretag-candidate", "release-candidate", "final-release")


def _now() -> str:
    return datetime.now(ZoneInfo("Europe/Paris")).isoformat()


def _load_entry(registry: Path, evidence_id: str) -> dict[str, object]:
    payload = yaml.safe_load(registry.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("unsupported external-evidence registry schema")
    entries = payload.get("evidence")
    if not isinstance(entries, dict) or evidence_id not in entries:
        raise KeyError(f"unknown external evidence: {evidence_id}")
    entry = entries[evidence_id]
    if not isinstance(entry, dict):
        raise ValueError(f"invalid external evidence entry: {evidence_id}")
    if entry.get("execution") != "forbidden":
        raise ValueError(
            f"external evidence {evidence_id!r} must explicitly forbid execution"
        )
    return entry


def validate(  # noqa: C901
    registry: Path,
    evidence_id: str,
    archive: Path | None,
    *,
    identity: str,
) -> dict[str, object]:
    """Return a machine-readable validation report for one external archive."""
    if identity not in IDENTITIES:
        raise ValueError(f"unsupported candidate identity: {identity}")
    registry = registry.resolve()
    entry = _load_entry(registry, evidence_id)
    declared = entry.get("archive")
    if not isinstance(declared, dict):
        raise ValueError(f"missing archive declaration for {evidence_id}")

    errors: list[str] = []
    expected_name = declared.get("filename")
    expected_bytes = declared.get("bytes")
    expected_sha256 = declared.get("sha256")
    persistent_url = declared.get("persistent_url")
    if not isinstance(expected_name, str) or not expected_name:
        errors.append("external archive filename has not been frozen")
    if not isinstance(expected_bytes, int) or expected_bytes < 0:
        errors.append("external archive byte size has not been frozen")
    if (
        not isinstance(expected_sha256, str)
        or len(expected_sha256) != 64
        or any(
            character not in "0123456789abcdefABCDEF" for character in expected_sha256
        )
    ):
        errors.append("external archive SHA-256 has not been frozen")
    if identity == "final-release" and (
        not isinstance(persistent_url, str) or not persistent_url.strip()
    ):
        errors.append("final-release evidence requires a persistent URL or DOI")

    observed: dict[str, object] | None = None
    if archive is None:
        errors.append("external archive path was not supplied")
    else:
        archive = archive.resolve()
        if not archive.is_file():
            errors.append(f"external archive is missing: {archive}")
        else:
            observed_sha256 = sha256_file(archive)
            observed = {
                "filename": archive.name,
                "bytes": archive.stat().st_size,
                "sha256": observed_sha256,
            }
            if isinstance(expected_name, str) and archive.name != expected_name:
                errors.append(
                    f"external archive filename mismatch: {archive.name!r} != "
                    f"{expected_name!r}"
                )
            if (
                isinstance(expected_bytes, int)
                and archive.stat().st_size != expected_bytes
            ):
                errors.append(
                    "external archive byte-size mismatch: "
                    f"{archive.stat().st_size} != {expected_bytes}"
                )
            if isinstance(expected_sha256, str) and len(expected_sha256) == 64:
                if observed_sha256.lower() != expected_sha256.lower():
                    errors.append("external archive SHA-256 mismatch")

    return {
        "schema_version": 1,
        "checked_at": _now(),
        "evidence_id": evidence_id,
        "identity": identity,
        "registry": registry.name,
        "execution_performed": False,
        "storage": entry.get("storage"),
        "inclusion_policy": entry.get("inclusion_policy"),
        "declared_archive": declared,
        "observed_archive": observed,
        "status": "valid" if not errors else "invalid",
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    """Validate one registered external-evidence package from CLI options."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--evidence-id", required=True)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--identity", choices=IDENTITIES, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    report = validate(
        args.registry,
        args.evidence_id,
        args.archive,
        identity=args.identity,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "valid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
