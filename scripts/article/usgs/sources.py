# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Verify and extract the authoritative USGS campaign sources."""

from __future__ import annotations

import csv
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from .common import sha256_file, write_json

USGS_ARCHIVE_SHA256 = "F9198B0FD85EE44145EA3A2C1605F9A8115718FA273B53D66B8229E196D9506A"
TRACERLPM_WORKBOOK_SHA256 = (
    "3853611F7D20709F536EC27A58E50FC7F459EEC2E5A40AE6CCEBD07E3D0DB1E1"
)
EXPECTED_MEMBERS = tuple(
    [
        f"Table_{number}_{name}.txt"
        for number, name in (
            (1, "Sites"),
            (2, "Ages"),
            (3, "Tracers"),
            (4, "LPM_ModOut"),
            (5, "DissGas_ModOut"),
            (6, "TrcOut"),
            (7, "Carbon14"),
            (8, "References"),
            (9, "FieldNames"),
            (10, "Abbreviations"),
        )
    ]
)


def _read_table(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open("r", encoding="cp1252", newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    if not rows:
        raise RuntimeError(f"empty USGS table: {path.name}")
    return rows[0], rows[1:]


def verify_sources(archive: Path, workbook: Path) -> None:
    """Verify the authoritative USGS archive and TracerLPM workbook hashes."""
    expected = {
        archive: USGS_ARCHIVE_SHA256,
        workbook: TRACERLPM_WORKBOOK_SHA256,
    }
    for path, digest in expected.items():
        if not path.is_file():
            raise FileNotFoundError(path)
        actual = sha256_file(path)
        if actual != digest:
            raise RuntimeError(f"unexpected SHA-256 for {path}: {actual} != {digest}")


def extract_and_audit(archive: Path, workbook: Path, output: Path) -> dict[str, Any]:
    """Extract exact source bytes and return a deterministic structural audit."""
    verify_sources(archive, workbook)
    output.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(archive) as source:
        members = tuple(sorted(source.namelist()))
        if members != tuple(sorted(EXPECTED_MEMBERS)):
            raise RuntimeError(f"unexpected USGS archive inventory: {members!r}")
        for name in EXPECTED_MEMBERS:
            target = output / name
            target.write_bytes(source.read(name))

    tables: list[dict[str, Any]] = []
    for name in EXPECTED_MEMBERS:
        path = output / name
        headers, rows = _read_table(path)
        lengths = Counter(len(row) for row in rows)
        tables.append(
            {
                "file": name,
                "sha256": sha256_file(path),
                "size_bytes": path.stat().st_size,
                "column_count": len(headers),
                "data_row_count": len(rows),
                "row_length_counts": dict(sorted(lengths.items())),
                "duplicate_headers": sorted(
                    header for header, count in Counter(headers).items() if count > 1
                ),
            }
        )
    table4 = next(item for item in tables if item["file"] == "Table_4_LPM_ModOut.txt")
    if table4["data_row_count"] != 1282 or table4["column_count"] != 181:
        raise RuntimeError(f"unexpected Table 4 structure: {table4}")
    audit = {
        "schema_version": 1,
        "source_archive": {
            "file": archive.name,
            "size_bytes": archive.stat().st_size,
            "sha256": sha256_file(archive),
        },
        "tracerlpm_workbook": {
            "file": workbook.name,
            "size_bytes": workbook.stat().st_size,
            "sha256": sha256_file(workbook),
        },
        "tables": tables,
    }
    write_json(output.parent / "source_audit.json", audit, canonical=True)
    return audit


def read_age_categories(table2_path: Path) -> dict[tuple[str, str], str]:
    """Map each USGS sample and date pair to its published age category."""
    headers, rows = _read_table(table2_path)
    index = {name: position for position, name in enumerate(headers)}
    required = {"SampleID", "SampleDate", "AgeCat"}
    if not required.issubset(index):
        raise RuntimeError(f"Table 2 is missing {sorted(required - set(index))}")
    return {
        (row[index["SampleID"]], row[index["SampleDate"]]): row[index["AgeCat"]]
        for row in rows
    }
